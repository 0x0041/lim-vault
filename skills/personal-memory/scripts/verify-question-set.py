#!/usr/bin/env python3
"""Check a recall question set before a run. Read-only: nothing is written except the report named by --out.

A set is a tab-separated file: id, question, expectation, comment, type (five columns; blank lines and lines
starting with # are skipped). Expectations, several through ";":
    fact:<id>                 a fact that is in force in the fact store
    note:<file stem>          a note of --notes-dir or of the qmd collection --note-collection
    doc:<collection>/<path>   a path in the qmd index; a folder prefix is allowed

Reports the number of rows, the spread over types, broken expectations, and duplicates: by id, by the normalised
text of the question, by one fact expected in several questions (reported, not an error).

Exit codes: 0 -- clean; 1 -- there are problems; 2 -- the check itself could not run.
"""
import argparse
import collections
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

TYPES = "fact,temporal,updated,preference,decision,environment"


def default_db():
    return Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes") / "memory_store.db"


def why_not_live(con, fid):
    """None when the fact is in force, otherwise the reason. The status lives in fact_versions, not in facts."""
    if not con.execute("SELECT 1 FROM fact_versions WHERE fact_id=? AND status='current' LIMIT 1", (fid,)).fetchone():
        return "no version in force"
    if con.execute("SELECT 1 FROM forgotten WHERE fact_id=?", (fid,)).fetchone():
        return "forgotten"
    merged = con.execute("SELECT into_fact_id FROM fact_merges WHERE from_fact_id=?", (fid,)).fetchone()
    return "merged into fact:%d" % merged[0] if merged else None


class Index:
    """Paths of the qmd collections, read once per collection with `qmd ls`."""

    def __init__(self, command):
        self.command, self.paths = command, {}

    def of(self, name):
        if name not in self.paths:
            run = subprocess.run([self.command, "ls", name], capture_output=True, text=True, timeout=60)
            if run.returncode:
                raise RuntimeError("%s ls %s: exit code %d" % (self.command, name, run.returncode))
            found = re.findall(r"qmd://" + re.escape(name) + r"/(\S.*)$", run.stdout, re.M)
            self.paths[name] = {p.strip() for p in found}
        return self.paths[name]


def check_expectation(e, con, index, a):
    """The reason an expectation is broken, or None."""
    if e.startswith("fact:"):
        return why_not_live(con, int(e[5:])) if e[5:].isdigit() else "the fact id is not a number"
    if e.startswith("note:"):
        name = e[5:] + ".md"
        if a.notes_dir and (a.notes_dir / name).is_file():
            return None
        if a.note_collection and any(os.path.basename(p) == name for p in index.of(a.note_collection)):
            return None
        return "note not found"
    if e.startswith("doc:"):
        coll, _, path = e[4:].partition("/")
        ok = path and any(p.startswith(path.rstrip("/")) for p in index.of(coll))
        return None if ok else "path not in the index"
    return "unknown kind of expectation"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sets", nargs="+", type=Path, help="question files (.tsv); pass every set in use, duplicates are found across them")
    ap.add_argument("--db", type=Path, default=default_db(), help="fact store (default: $HERMES_HOME/memory_store.db)")
    ap.add_argument("--notes-dir", type=Path, help="folder with the files behind note: expectations")
    ap.add_argument("--note-collection", default="notes", help="qmd collection behind note: expectations (default: notes)")
    ap.add_argument("--qmd", default="qmd", help="qmd command")
    ap.add_argument("--types", default=TYPES, help="allowed values of the type column (default: %(default)s)")
    ap.add_argument("--out", type=Path, help="also write the report to this file")
    a = ap.parse_args()

    types = {t.strip() for t in a.types.split(",")}
    index, con = Index(a.qmd), None
    ids, texts, by_type, fact_of = {}, {}, collections.Counter(), {}
    lines, bad = [], []
    try:
        for path in a.sets:
            rows = 0
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip() or line.startswith("#"):
                    continue
                where = "%s:%d" % (path.name, n)
                parts = line.split("\t")
                if len(parts) != 5:
                    bad.append("%s: %d columns instead of 5" % (where, len(parts)))
                    continue
                rid, question, expect, _comment, qtype = (p.strip() for p in parts)
                rows += 1
                by_type[qtype] += 1
                if rid in ids:
                    bad.append("%s: id %s is already used in %s" % (where, rid, ids[rid]))
                ids[rid] = where
                key = re.sub(r"\W+", " ", question.lower()).strip()
                if key in texts:
                    bad.append("%s: the same question as %s" % (where, texts[key]))
                texts[key] = rid
                if qtype not in types:
                    bad.append("%s: type %r is not in the list" % (where, qtype))
                wanted = [x.strip() for x in expect.split(";") if x.strip()]
                if not wanted:
                    bad.append("%s: empty expectation" % where)
                for e in wanted:
                    if e.startswith("fact:") and con is None:
                        con = sqlite3.connect(a.db.resolve().as_uri() + "?mode=ro", uri=True)
                    why = check_expectation(e, con, index, a)
                    if why:
                        bad.append("%s: %s -- %s" % (where, e, why))
                    if e.startswith("fact:"):
                        fact_of.setdefault(e, []).append(rid)
            lines.append("%s: %d rows" % (path.name, rows))
    except (OSError, UnicodeDecodeError, sqlite3.Error, subprocess.SubprocessError, RuntimeError) as err:
        print("the check could not run: %s" % err, file=sys.stderr)
        return 2
    finally:
        if con is not None:
            con.close()

    lines.append("questions: %d" % sum(by_type.values()))
    lines.append("by type: " + ", ".join("%s %d" % kv for kv in sorted(by_type.items())))
    shared = {f: r for f, r in fact_of.items() if len(r) > 1}
    lines.append("facts expected in several questions: %d" % len(shared))
    lines += ["   %s <- %s" % (f, ", ".join(r)) for f, r in sorted(shared.items())]
    lines.append("problems: %d" % len(bad))
    lines += ["   " + b for b in bad]
    text = "\n".join(lines) + "\n"
    print(text, end="")
    if a.out:
        a.out.write_text(text, encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
