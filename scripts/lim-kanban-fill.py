#!/usr/bin/env python3
"""Create task cards on the Hermes kanban board from a TSV file.

One line of the TSV file is one card. Every card body starts with a key line,
``Key. <key>``, and the same key is passed to ``hermes kanban create`` as its
idempotency key. A card whose key is already on the board (in any status but
archived) is left as it is, so a re-run never makes a second copy.

Placements (the ``placement`` column):

  task      a regular card: ``todo``, under its parent when the row has one
  epic      a container card: created ``blocked``, with a comment telling the
            dispatcher not to run it -- the work is done by the child cards
  blocked   a card waiting for the owner's answer: created ``blocked``, with a
            comment
  deferred  parked backlog: created ``blocked`` and then ``schedule``-d. The
            status ``scheduled`` without a deadline is a card the dispatcher
            never takes; un-park it with ``hermes kanban promote <id>``.

TSV format: tab-separated, one header line; blank lines and ``#`` lines are
ignored. Columns may follow in any order; these are required::

  key  title  placement  priority  parent  body  comment

Inside a cell ``\\n`` is a newline, ``\\t`` a tab, ``\\\\`` a backslash.
``placement`` empty means ``task``. ``priority`` is an integer or empty.
``parent`` is the key of another card -- already on the board, or given by an
earlier row (parents come before children). ``comment`` is a free note added
once, to a card created by this run. See ``examples/kanban-fill.example.tsv``.

Usage::

  lim-kanban-fill.py [--dry-run] [--board SLUG] [--out FILE] CARDS.tsv

``--dry-run`` reads the board (``list --json``) and prints what would be
created; nothing is created, scheduled or commented, and no report file is
written. A real run ends with a TSV report -- status, id, title, ``created`` or
``existing`` -- next to the script, unless ``--out`` names another file.

Exit codes: 0 -- done, also when every card already existed; 1 -- a malformed
row, a parent without an earlier row, or a failed ``hermes kanban`` call.
Requires: python3 (standard library only) and the ``hermes`` CLI with kanban.
"""
import argparse
import json
import os
import subprocess
import sys

KEY_PREFIX = "Key. "
DEFER_REASON = ("Deferred (backlog): parked until the owner lifts the hold -- do not touch. "
                "Un-park: hermes kanban promote <id>.")
EPIC_COMMENT = "Container epic: the dispatcher must not run it; the work is done by the child cards."
BLOCKED_COMMENT = "Waiting for the owner's answer (needs_input)."
COLUMNS = ("key", "title", "placement", "priority", "parent", "body", "comment")
PLACEMENTS = ("task", "epic", "blocked", "deferred")


def unescape(cell):
    """``\\n`` -> newline, ``\\t`` -> tab, ``\\\\`` -> backslash; anything else stays as it is."""
    out, i = [], 0
    while i < len(cell):
        ch = cell[i]
        if ch == "\\" and i + 1 < len(cell) and cell[i + 1] in "nt\\":
            out.append({"n": "\n", "t": "\t", "\\": "\\"}[cell[i + 1]])
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


class Card:
    """One TSV row, checked."""

    def __init__(self, line_no, row):
        where = "line %d" % line_no
        self.line = line_no
        self.key = row.get("key", "").strip()
        self.title = unescape(row.get("title", "")).strip()
        placement = row.get("placement", "").strip().lower()
        self.placement = placement or "task"
        self.priority = None
        priority = row.get("priority", "").strip()
        if priority:
            try:
                self.priority = int(priority)
            except ValueError:
                raise SystemExit("%s: priority is not an integer: %r" % (where, priority))
        parent = row.get("parent", "").strip()
        self.parent = None if parent in ("", "-") else parent
        self.body = unescape(row.get("body", ""))
        self.comment = unescape(row.get("comment", "")).strip() or None
        if not self.key:
            raise SystemExit("%s: empty key" % where)
        if not self.title:
            raise SystemExit("%s: empty title (key %s)" % (where, self.key))
        if self.placement not in PLACEMENTS:
            raise SystemExit("%s: unknown placement %r (one of: %s)"
                             % (where, self.placement, ", ".join(PLACEMENTS)))

    def body_text(self):
        """The card body: the key line first, then the free text of the row."""
        parts = [KEY_PREFIX + self.key]
        if self.body.strip():
            parts += ["", self.body.strip("\n")]
        return "\n".join(parts) + "\n"


def parse_json(out, what):
    """The JSON of a kanban call; a listing is the list under ``tasks`` or the list itself."""
    try:
        data = json.loads(out)
    except ValueError:
        raise SystemExit("%s: not JSON: %s" % (what, out[:200]))
    return data.get("tasks", data) if isinstance(data, dict) else data


def keys_in(tasks):
    """Cards by their ``Key.`` line: the re-run protection that does not depend on the CLI key."""
    found = {}
    for task in tasks:
        lines = (task.get("body") or "").splitlines()
        if lines and lines[0].startswith(KEY_PREFIX):
            found[lines[0][len(KEY_PREFIX):].strip()] = task
    return found


def read_cards(path):
    """Cards from a TSV file, in file order; the header names the columns."""
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.read().splitlines()
    except OSError as exc:
        raise SystemExit("cannot read %s: %s" % (path, exc.strerror))
    header = None
    cards = []
    for line_no, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        cells = line.split("\t")
        if header is None:
            header = [cell.strip().lower() for cell in cells]
            missing = [name for name in COLUMNS if name not in header]
            if missing:
                raise SystemExit("%s, line %d: header lacks the columns: %s"
                                 % (path, line_no, ", ".join(missing)))
            continue
        cells += [""] * (len(header) - len(cells))
        cards.append(Card(line_no, dict(zip(header, cells))))
    if header is None:
        raise SystemExit("%s: no header line" % path)
    return cards


def validate(cards, board):
    """Fail before anything is created: duplicate keys, a parent that comes later or never."""
    available = set(board.ids)
    seen = set()
    for card in cards:
        if card.key in seen:
            raise SystemExit("line %d: duplicate key %r" % (card.line, card.key))
        if card.parent and card.parent not in available:
            raise SystemExit("line %d: parent key %r is neither on the board nor given by an earlier row"
                             % (card.line, card.parent))
        seen.add(card.key)
        available.add(card.key)


class Board:
    """Every board call goes through here: ``hermes kanban [--board SLUG] ARGS...``."""

    def __init__(self, board=None, dry_run=False):
        self.board = board
        self.dry_run = dry_run
        self.keys = {}    # key -> the card as the board lists it
        self.ids = {}     # key -> card id, known from the board or from this run

    def run(self, *args):
        command = ["hermes", "kanban"]
        if self.board:
            command += ["--board", self.board]
        proc = subprocess.run(command + list(args), capture_output=True, text=True)
        return proc.returncode, proc.stdout, proc.stderr

    def load_keys(self):
        """The cards on the board by their ``Key.`` line."""
        code, out, err = self.run("list", "--json")
        if code != 0:
            raise SystemExit("kanban list --json: %s" % (err.strip() or "exit %d" % code))
        self.keys = keys_in(parse_json(out, "kanban list --json"))
        self.ids = {key: card.get("id") for key, card in self.keys.items()}

    def comment(self, task_id, text):
        code, out, err = self.run("comment", task_id, text)
        if code != 0:
            print("warning: comment on %s failed: %s" % (task_id, (err or out).strip()[:200]), file=sys.stderr)

    def create(self, card):
        """(id, status, flag): ``existing`` when the key is on the board already."""
        known = self.keys.get(card.key)
        if known is not None:
            return known.get("id"), known.get("status"), "existing"
        parent_id = self.ids.get(card.parent) if card.parent else None
        if card.parent and not parent_id:
            raise SystemExit("line %d: parent key %r has no card" % (card.line, card.parent))
        args = ["create", card.title, "--body", card.body_text(), "--json", "--idempotency-key", card.key]
        if parent_id:
            args += ["--parent", parent_id]
        if card.placement != "task":
            # epic, blocked and deferred all start as blocked
            args += ["--initial-status", "blocked"]
        if card.priority is not None:
            args += ["--priority", str(card.priority)]
        if self.dry_run:
            return "(new: %s)" % card.key, "(dry run)", "would-create"
        code, out, err = self.run(*args)
        if code != 0:
            raise SystemExit("create %s: %s %s" % (card.title, out[:200], err[:200]))
        data = parse_json(out, "create " + card.title)
        task_id = data["id"]
        status = data.get("status")
        if card.placement == "deferred":
            # deferred: blocked -> schedule -> scheduled (no deadline: the dispatcher does not take it)
            code, out, err = self.run("schedule", task_id, DEFER_REASON)
            if code != 0:
                raise SystemExit("schedule %s: %s %s" % (task_id, out[:200], err[:200]))
            status = "scheduled"
        note = {"epic": EPIC_COMMENT, "blocked": BLOCKED_COMMENT}.get(card.placement)
        for text in (note, card.comment):
            if text:
                self.comment(task_id, text)
        return task_id, status, "created"


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="lim-kanban-fill.py",
        description="Create task cards on the Hermes kanban board from a TSV file; a re-run creates nothing twice.",
        epilog="Placements: task, epic, blocked, deferred. In a cell: \\n newline, \\t tab, \\\\ backslash. "
               "Exit codes: 0 done, 1 a malformed row or a failed kanban call.")
    parser.add_argument("cards", metavar="CARDS.tsv", help="one card per line; the header names the columns")
    parser.add_argument("--dry-run", action="store_true",
                        help="read the board and print what would be created; change nothing, write no report")
    parser.add_argument("--board", metavar="SLUG",
                        help="board slug for `hermes kanban --board` (default: the default board)")
    parser.add_argument("--out", metavar="FILE", help="report file (default: result.tsv next to this script)")
    args = parser.parse_args(argv)

    cards = read_cards(args.cards)
    board = Board(args.board, args.dry_run)
    board.load_keys()
    validate(cards, board)

    rows = []
    for card in cards:
        task_id, status, flag = board.create(card)
        board.ids[card.key] = task_id
        rows.append((status or "-", task_id, card.title, flag))

    rows.sort(key=lambda row: (row[3] == "existing", row[2]))
    if not args.dry_run:
        report = args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), "result.tsv")
        with open(report, "w", encoding="utf-8") as handle:
            for status, task_id, title, flag in rows:
                handle.write("%s\t%s\t%s\t%s\n" % (status, task_id, title, flag))
    for status, task_id, title, flag in rows:
        print("%-10s %-16s %s  [%s]" % (status, task_id, title, flag))
    created = sum(1 for row in rows if row[3] != "existing")
    print("cards processed: %d, %s: %d, already on the board: %d"
          % (len(rows), "would be created" if args.dry_run else "created", created, len(rows) - created))
    return 0


if __name__ == "__main__":
    sys.exit(main())
