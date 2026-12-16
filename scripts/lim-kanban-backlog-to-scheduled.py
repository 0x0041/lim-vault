#!/usr/bin/env python3
"""Move the parked backlog from ``triage`` to ``scheduled`` in place: "parked until the owner lifts the hold".

``scheduled`` without a deadline is "parked until an event": the dispatcher does
not take such a card; only an explicit command (``hermes kanban promote``) lifts
the hold. Every card in ``triage`` is scheduled with one bulk call per group --
cards, then epics (recognised by a title prefix, ``--epic-prefix``). A re-run is
safe: only cards still in ``triage`` are taken.

This is the light variant of ``lim-kanban-triage-to-scheduled.py``, which
recreates the cards because on the board it was written for a card in ``triage``
did not accept a plain ``schedule``. Try this one first on a test board; if the
cards stay in ``triage``, use the recreating one.

Usage::

  lim-kanban-backlog-to-scheduled.py [--dry-run] [--board SLUG] [--epic-prefix PREFIX] [--reason TEXT]

Exit codes: 0 -- done; 1 -- a failed ``hermes kanban`` call.
Requires: python3 (standard library only) and the ``hermes`` CLI with kanban.
"""
import argparse
import json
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


def kanban(board, *args):
    """``hermes kanban [--board SLUG] ARGS...`` -> (exit code, stdout, stderr)."""
    command = ["hermes", "kanban"]
    if board:
        command += ["--board", board]
    proc = subprocess.run(command + list(args), capture_output=True, text=True)
    return proc.returncode, proc.stdout, proc.stderr


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="lim-kanban-backlog-to-scheduled.py",
        description="Move the backlog out of triage in place: `schedule` on every card in triage, "
                    "one bulk call per group (cards, then epics). A re-run takes only what is still in triage.")
    parser.add_argument("--dry-run", action="store_true",
                        help="list triage and print the calls; schedule nothing")
    parser.add_argument("--board", metavar="SLUG",
                        help="board slug for `hermes kanban --board` (default: the default board)")
    parser.add_argument("--epic-prefix", default="", metavar="PREFIX",
                        help="cards whose title starts with it are epics and are scheduled as a separate group "
                             "(default: no epics, one call)")
    parser.add_argument("--reason", default=REASON,
                        help="reason recorded by `schedule` (default: the parked-backlog note)")
    args = parser.parse_args(argv)

    code, out, err = kanban(args.board, "list", "--status", "triage", "--json")
    if code != 0:
        raise SystemExit("list --status triage: %s" % (err.strip() or "exit %d" % code))
    tasks = parse_json(out, "list --status triage")
    is_epic = lambda task: bool(args.epic_prefix) and (task.get("title") or "").startswith(args.epic_prefix)  # noqa: E731
    groups = (("cards", [task for task in tasks if not is_epic(task)]),
              ("epics", [task for task in tasks if is_epic(task)]))
    print("in triage: cards %d, epics %d" % (len(groups[0][1]), len(groups[1][1])))

    for label, group in groups:
        if not group:
            continue
        first, rest = group[0]["id"], [task["id"] for task in group[1:]]
        # The positional pair goes first and `--ids` trails: with a leading `--ids` the argument
        # parser hands the positionals to the list and the call fails.
        command = ["schedule", first, args.reason] + (["--ids"] + rest if rest else [])
        if args.dry_run:
            print("dry run: would schedule %d %s: %s" % (len(group), label, " ".join([first] + rest)))
            continue
        code, out, err = kanban(args.board, *command)
        lines = (out or err).strip().splitlines()
        tail = lines[-1][:120] if lines else ""
        print("%s: %d scheduled -> code %d | %s" % (label, len(group), code, tail))

    code, out, _ = kanban(args.board, "stats")
    print(out.strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
