#!/usr/bin/env python3
"""Move the parked backlog from ``triage`` to ``scheduled``: "parked until the owner lifts the hold".

On the board this script was written for, a card in ``triage`` could not be
moved by a plain command, so every card is recreated: ``create --initial-status
blocked``, then ``schedule`` -- the status ``scheduled`` without a deadline, which
the dispatcher does not take (un-park: ``hermes kanban promote <id>``) -- and the
old card is archived. Title, body and priority are kept; in the bodies the old
epic ids are replaced by the new ones. A re-run is safe: only cards in ``triage``
are taken.

Epics are recognised by a title prefix (``--epic-prefix``) and recreated first, so
that their new ids can be substituted into the other bodies; without a prefix every
card is recreated as it is. Cards named by ``--skip-title`` are left alone.

Usage::

  lim-kanban-triage-to-scheduled.py [--dry-run] [--board SLUG] [--epic-prefix PREFIX]
                                    [--skip-title TITLE] [--reason TEXT] [--out FILE]

``--dry-run`` lists ``triage`` and prints the plan; nothing is recreated or
archived. A real run writes the old-to-new id map (two tab-separated columns)
next to the script as ``lim-kanban-triage-to-scheduled-<YYYYMMDD>.tsv``, unless
``--out`` names another file. The map is what notes and messages that cite old
card ids need: the old id lives on in the archive, the live card has the new one.

Exit codes: 0 -- done; 1 -- a failed ``hermes kanban`` call.
Requires: python3 (standard library only) and the ``hermes`` CLI with kanban.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

REASON = ("Deferred (backlog): parked until the owner lifts the hold -- do not touch. "
          "Un-park: hermes kanban promote <id>.")


def parse_json(out, what):
    """The JSON of a kanban call; a listing is the list under ``tasks`` or the list itself."""
    try:
        data = json.loads(out)
    except ValueError:
        raise SystemExit("%s: not JSON: %s" % (what, out[:200]))
    return data.get("tasks", data) if isinstance(data, dict) else data


class Board:
    """Every board call goes through here: ``hermes kanban [--board SLUG] ARGS...``."""

    def __init__(self, board=None):
        self.board = board

    def run(self, *args):
        command = ["hermes", "kanban"]
        if self.board:
            command += ["--board", self.board]
        proc = subprocess.run(command + list(args), capture_output=True, text=True)
        return proc.returncode, proc.stdout, proc.stderr

    def listed(self, status):
        code, out, err = self.run("list", "--status", status, "--json")
        if code != 0:
            raise SystemExit("list --status %s: %s" % (status, err.strip() or "exit %d" % code))
        return parse_json(out, "list --status " + status)

    def recreate(self, task, body, reason):
        """A new card in ``scheduled`` with the old one's title, body and priority."""
        code, out, err = self.run("create", task["title"], "--body", body, "--initial-status", "blocked",
                                  "--priority", str(task.get("priority") or 0), "--json")
        if code != 0:
            raise SystemExit("create %s: %s %s" % (task["title"], out[:200], err[:200]))
        new_id = parse_json(out, "create " + task["title"])["id"]
        # blocked -> schedule -> scheduled (no deadline: the dispatcher does not take it)
        code, out, err = self.run("schedule", new_id, reason)
        if code != 0:
            raise SystemExit("schedule %s: %s %s" % (new_id, out[:200], err[:200]))
        return new_id


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="lim-kanban-triage-to-scheduled.py",
        description="Move the backlog out of triage: every card is recreated as scheduled (no deadline) "
                    "and the old card is archived. A re-run takes only what is still in triage.")
    parser.add_argument("--dry-run", action="store_true",
                        help="list triage and print the plan; recreate and archive nothing")
    parser.add_argument("--board", metavar="SLUG",
                        help="board slug for `hermes kanban --board` (default: the default board)")
    parser.add_argument("--epic-prefix", default="", metavar="PREFIX",
                        help="cards whose title starts with it are epics: recreated first, their new ids "
                             "replace the old ones in the other bodies (default: no epics)")
    parser.add_argument("--skip-title", action="append", default=[], metavar="TITLE",
                        help="leave the card with exactly this title alone (repeatable)")
    parser.add_argument("--reason", default=REASON,
                        help="reason recorded by `schedule` (default: the parked-backlog note)")
    parser.add_argument("--out", metavar="FILE",
                        help="old-to-new id map (default: lim-kanban-triage-to-scheduled-<date>.tsv next to this script)")
    args = parser.parse_args(argv)

    board = Board(args.board)
    skip = set(args.skip_title)
    triage = [task for task in board.listed("triage") if (task.get("title") or "") not in skip]
    epic_ids = {task["id"] for task in triage
                if args.epic_prefix and (task.get("title") or "").startswith(args.epic_prefix)}
    epics = [task for task in triage if task["id"] in epic_ids]
    rest = [task for task in triage if task["id"] not in epic_ids]
    print("in triage: epics %d, other cards %d" % (len(epics), len(rest)))

    if args.dry_run:
        for label, group in (("epic", epics), ("card", rest)):
            for task in group:
                print("would recreate as scheduled (%s): %s  %s" % (label, task["id"], task.get("title")))
        print("dry run: nothing recreated, nothing archived")
        return 0

    renamed = {}
    for task in epics:
        renamed[task["id"]] = board.recreate(task, task.get("body") or "", args.reason)
    for task in rest:
        body = task.get("body") or ""
        for old, new in renamed.items():
            body = body.replace(old, new)
        renamed[task["id"]] = board.recreate(task, body, args.reason)

    archived = 0
    for task in triage:
        code, out, err = board.run("archive", task["id"])
        if code == 0:
            archived += 1
        else:
            print("not archived:", task["id"], (err or out).strip()[:120])

    report = args.out or os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "lim-kanban-triage-to-scheduled-%s.tsv" % datetime.date.today().strftime("%Y%m%d"))
    with open(report, "w", encoding="utf-8") as handle:
        for old, new in renamed.items():
            handle.write("%s\t%s\n" % (old, new))
    print("cards recreated: %d; old cards archived: %d; id map: %s" % (len(renamed), archived, report))
    code, out, _ = board.run("stats")
    print(out.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
