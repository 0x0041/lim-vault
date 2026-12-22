#!/usr/bin/env python3
"""What a relevance floor buys and costs, computed from the saved scores of one calibration. Offline, takes seconds.

For every floor it prints, per channel, how many questions were hit, how many had all expectations found, and how
many negative questions came back with a false hit. The other floors stay as the calibration proposed them.

How to read it: on a flat stretch the hits do not change, so the floor is chosen by the rule about false hits and
not by the look of the number. A floor that rests on one negative question is a fit to that question; say so.

Needs the lim-graph plugin with eval/calibrate_rerank.py: the counting rules are imported from it, so the sweep and
the calibration cannot disagree. Run it with the interpreter that runs the calibration.

Exit codes: 0 -- done; 2 -- no plugin, no calibration, or an incomplete one.
"""
import argparse
import json
import os
import sys
from pathlib import Path

CHANNEL_COLUMNS = (("hit", "hit"), ("all", "all found"), ("false", "false"))


def default_eval_dir():
    return Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes") / "plugins" / "lim-graph" / "eval"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("calibration", type=Path, help="JSON written by calibrate_rerank.py")
    ap.add_argument("key", choices=("seeds", "graph", "qmd", "sessions", "qmd_short"), help="which floor to sweep")
    ap.add_argument("floors", help="comma-separated values, for example 0.3,0.4,0.5")
    ap.add_argument("--eval-dir", type=Path, default=default_eval_dir(),
                    help="folder with calibrate_rerank.py (default: $HERMES_HOME/plugins/lim-graph/eval)")
    a = ap.parse_args()
    try:
        floors = [float(x) for x in a.floors.split(",")]
    except ValueError:
        ap.error("floors must be numbers separated by commas")

    if not (a.eval_dir / "calibrate_rerank.py").is_file():
        print("no calibrate_rerank.py in %s (set --eval-dir)" % a.eval_dir, file=sys.stderr)
        return 2
    try:
        data = json.loads(a.calibration.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print("cannot read the calibration: %s" % err, file=sys.stderr)
        return 2
    if not data.get("complete") or not (data.get("analysis") or {}).get("proposed"):
        print("the calibration is incomplete: a sweep over it means nothing", file=sys.stderr)
        return 2

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(a.eval_dir.resolve()))
    import calibrate_rerank  # noqa: E402

    cases = list(data["rows"].values())
    proposed = dict(data["analysis"]["proposed"])
    print("%s | sweeping %s | other floors: %s" % (a.calibration.name, a.key, {k: v for k, v in proposed.items() if k != a.key}))
    for floor in floors:
        r = calibrate_rerank.tally(cases, {**proposed, a.key: floor}, data["per_folder"], data["short_max_tokens"])
        cells = ["%s %s" % (label, " ".join("%s=%s" % kv for kv in r[c].items())) for c, label in CHANNEL_COLUMNS]
        print("%-7g of %d | %s | false in any channel %d of %d" % (floor, r["of"], " | ".join(cells), r["false_any"], r["negatives"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
