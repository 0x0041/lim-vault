#!/usr/bin/env python
"""Bulk-import facts into the active memory provider's fact_store without an LLM in the loop.

Run with the Hermes python of the CURRENT dependency environment (see references/local-recall.md):
  <venv>/bin/python import_facts.py --facts facts.json [--provider NAME] [--dry-run] [--no-catch-up] [--log out.json]

facts.json is a list of entries:
  {"content": "one standalone sentence", "origin": "said|confirmed|inferred",
   "category": "user_pref|project|tool|general", "keywords": ["synonym", ...],
   "valid_from": "YYYY-MM-DD"  (optional, only when known)}

Each entry goes through the provider's own `fact_store add` handler, so secret screening, entity linking,
duplicate / conflict detection and history apply exactly as in a session. Origins and dates are kept from
the source system; nothing is marked as freshly confirmed. The script never touches built-in USER.md / MEMORY.md.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

ORIGINS = {"said", "confirmed", "inferred"}
CATEGORIES = {"user_pref", "project", "tool", "general"}


def find_repo() -> Path:
    cands = []
    env = os.environ.get("HERMES_AGENT_DIR")
    if env:
        cands.append(Path(env))
    home = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
    cands.append(home / "hermes-agent")
    exe = shutil.which("hermes")
    if exe:
        cands.extend(Path(exe).resolve().parents)
    for c in cands:
        if (c / "plugins" / "memory" / "__init__.py").exists():
            return c
    sys.exit("hermes-agent repo not found: set HERMES_AGENT_DIR or run from a Hermes shell")


def active_provider(explicit: str | None) -> str:
    if explicit:
        return explicit
    try:
        from hermes_cli.config import cfg_get, load_config  # type: ignore

        return cfg_get(load_config(), "memory", "provider", default=None) or ""
    except Exception:  # noqa: BLE001 - older cores name it differently; ask the CLI
        import subprocess

        out = subprocess.run(["hermes", "config", "get", "memory.provider"], capture_output=True, text=True)
        return out.stdout.strip().splitlines()[-1] if out.returncode == 0 and out.stdout.strip() else ""


def load_facts(path: Path) -> list[dict]:
    data = json.loads(path.read_text())
    if isinstance(data, dict):
        data = data.get("facts", [])
    problems = []
    for i, f in enumerate(data):
        if not isinstance(f, dict) or not str(f.get("content", "")).strip():
            problems.append(f"#{i}: content missing")
            continue
        if f.get("origin") not in ORIGINS:
            problems.append(f"#{i}: origin must be one of {sorted(ORIGINS)}")
        if f.get("category") not in CATEGORIES:
            problems.append(f"#{i}: category must be one of {sorted(CATEGORIES)}")
        if not isinstance(f.get("keywords", []), list):
            problems.append(f"#{i}: keywords must be a list")
    if problems:
        sys.exit("invalid facts file:\n  " + "\n  ".join(problems))
    return data


def stats(p) -> dict:
    return json.loads(p.handle_tool_call("fact_store", {"action": "stats"}))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--facts", required=True, type=Path)
    ap.add_argument("--provider", default=None, help="provider name (default: memory.provider from config.yaml)")
    ap.add_argument("--dry-run", action="store_true", help="validate and print, write nothing")
    ap.add_argument("--no-catch-up", action="store_true", help="skip the vector backfill after import")
    ap.add_argument("--log", type=Path, default=None, help="write per-fact results and final stats here (JSON)")
    a = ap.parse_args()

    facts = load_facts(a.facts)
    by = lambda k: {v: sum(1 for f in facts if f.get(k) == v) for v in sorted({f.get(k) for f in facts})}  # noqa: E731
    print(f"{len(facts)} facts | origin {by('origin')} | category {by('category')}")
    for f in facts:
        print(f"  [{f.get('origin'):9s}] {f.get('valid_from') or '----------'} {f['content'][:72]}")
    if a.dry_run:
        print("dry run: nothing written")
        return 0

    repo = find_repo()
    sys.path.insert(0, str(repo))
    os.environ.setdefault("HERMES_HOME", str(Path.home() / ".hermes"))
    from plugins.memory import load_memory_provider  # noqa: E402

    name = active_provider(a.provider)
    if not name:
        sys.exit("no active memory.provider in config.yaml; pass --provider")
    p = load_memory_provider(name, register_skills=False)
    if p is None:
        sys.exit(f"provider {name!r} could not be loaded")
    p.initialize(session_id=f"import-facts-{time.strftime('%Y%m%d-%H%M%S')}")
    before = stats(p)
    log = []
    for f in facts:
        args = {"action": "add", "content": f["content"].strip(), "origin": f["origin"],
                "category": f["category"], "keywords": f.get("keywords", [])}
        if f.get("valid_from"):
            args["valid_from"] = f["valid_from"]
        try:
            r = json.loads(p.handle_tool_call("fact_store", args))
            if not isinstance(r, dict):
                r = {"raw": r}
        except Exception as exc:  # noqa: BLE001 - one bad fact must not stop the batch
            r = {"error": repr(exc)}
        similar = r.get("similar") or r.get("similar_facts") or []
        conflicts = r.get("conflicts") or r.get("possible_conflicts") or []
        entry = {"content": f["content"][:80], "valid_from": f.get("valid_from"), "origin": f["origin"],
                 "fact_id": r.get("fact_id", r.get("id")), "similar": len(similar), "conflicts": len(conflicts),
                 "status": "error" if "error" in r else "ok"}
        if "error" in r:
            entry["error"] = r["error"]
        log.append(entry)
        print(("OK  " if entry["status"] == "ok" else "ERR "), f"{entry['valid_from'] or '----------'} {entry['origin']:9s}",
              f"similar={entry['similar']} conflicts={entry['conflicts']} |", f["content"][:60])
    # Vectors are computed after a turn in a session; a migration has no turn, so backfill explicitly
    # on the same initialized instance (a reload may hand back a closed store).
    if not a.no_catch_up and hasattr(p, "_catch_up_vectors"):
        for _ in range(8):
            s = stats(p).get("search_by_meaning", {})
            if not s.get("waiting"):
                break
            p._catch_up_vectors()
            time.sleep(1)
    after = stats(p)
    p.shutdown()

    sbm = after.get("search_by_meaning", {})
    print(f"\nfacts: {before.get('facts')} -> {after.get('facts')} | vectors {sbm.get('facts_with_vector')} "
          f"| waiting {sbm.get('waiting')} | meaning: {sbm.get('status')}")
    errors = [e for e in log if e["status"] != "ok"]
    if errors:
        print(f"ERRORS: {len(errors)} (see log)")
    if "numpy" in str(sbm.get("status", "")):
        print("note: this python lacks the provider's deps — rerun with the current environment's "
              "venv/bin/python (installs/<id>/facts.json -> packages.venv.environment)")
    if a.log:
        a.log.write_text(json.dumps({"log": log, "stats": after}, ensure_ascii=False, indent=1))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
