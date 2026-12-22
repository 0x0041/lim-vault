#!/usr/bin/env python3
"""Run a script of the lim-graph evaluation with another relevance.json, leaving the live one untouched.

Why: the gateway reads the live file on every recall. Editing it to try a candidate model or other floors changes the
answers the owner gets while the run is going. This wrapper replaces relevance.load_config before the target script
starts, so every call inside the limgraph package sees the copy.

    run-eval-alt-config.py --config candidate.json --show
    run-eval-alt-config.py --config candidate.json <plugin>/eval/eval.py --baseline <plugin>/eval/candidate.json --report out.md

Always run --show first: it prints the reranker model and the floors in effect, live and substituted. Keys are neither
read nor printed. Arguments after the target script are passed to it unchanged.
"""
import argparse
import os
import runpy
import sys
from pathlib import Path


def default_plugin_dir():
    return Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes") / "plugins" / "lim-graph"


def summary(cfg):
    keys = [k for k in cfg if k.startswith("floors")]
    return "model=%s %s" % ((cfg.get("rerank") or {}).get("model", "-"), " ".join("%s=%s" % (k, cfg[k]) for k in keys))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, required=True, help="the copy of relevance.json to use")
    ap.add_argument("--plugin-dir", type=Path, default=default_plugin_dir(),
                    help="lim-graph plugin (default: $HERMES_HOME/plugins/lim-graph)")
    ap.add_argument("--show", action="store_true", help="print the live and the substituted settings and stop")
    ap.add_argument("target", nargs="?", type=Path, help="eval.py or calibrate_rerank.py")
    ap.add_argument("args", nargs=argparse.REMAINDER, help="arguments of the target script")
    a = ap.parse_args()
    if not a.config.is_file():
        ap.error("no such file: %s" % a.config)
    if not (a.plugin_dir / "limgraph" / "relevance.py").is_file():
        ap.error("no limgraph package in %s (set --plugin-dir)" % a.plugin_dir)
    if not a.show and a.target is None:
        ap.error("name the script to run, or use --show")

    sys.dont_write_bytecode = True
    sys.path.insert(0, str(a.plugin_dir.resolve()))
    from limgraph import relevance  # noqa: E402

    real, copy = relevance.load_config, a.config.resolve()

    def load_config(path=None):
        """An explicit path wins over the substituted file, the substituted file wins over the live one."""
        return real(path if path is not None else copy)

    if a.show:
        print("live:        " + summary(real()))
        print("substituted: " + summary(load_config()))
        return 0
    relevance.load_config = load_config
    sys.argv = [str(a.target), *a.args]
    runpy.run_path(str(a.target), run_name="__main__")
    return 0


if __name__ == "__main__":
    sys.exit(main())
