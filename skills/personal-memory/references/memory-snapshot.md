# Memory snapshot for the outside

When: the assistant's memory is needed outside the home — a stand with a foreign stack, an external executor, another system that is given real data for checks. The rule: what leaves is an agreed snapshot, not access. Isolation, read-only mounting and a secret check before the export — the skill `untrusted-code`, `references/container-stand.md`.

## What goes into the snapshot

| Layer | Form | Why exactly so |
|---|---|---|
| Active facts | one file per fact + `facts.jsonl` | what the memory answers now |
| Withdrawn facts | a separate directory, "Status: no longer valid" in the header of the record | the check "a withdrawn record came back" — not a hit, a precision defect |
| Documents | exactly the files that are active in the qmd index, laid out by collections | otherwise the measurement runs on data the search does not see |
| Evaluation set | questions, negatives, the baseline, the "expectation → source" map | outside it cannot be reconstructed what counted as a hit |
| Manifest | files, bytes, sha256, counters per collection, the list of excluded ones | acceptance of the snapshot and reproducibility |

## Procedure

1. Open the sources read-only: the database — `file:…?mode=ro`, the index and the vault — by reading files. The snapshot does not change the live memory.
2. Take the list of documents from the index (active rows), not by walking directories: a walk pulls deleted, unindexed and search-invisible things.
3. A copy of the database — with the means of the DBMS itself, then the single-journal mode: a copy without `-wal` / `-shm` otherwise does not open read-only.
4. Check the map of expectations before handing over: every expectation must resolve to an existing path of the snapshot. Unresolved ones — into the manifest and the report; a snapshot with unresolved expectations is not considered ready.
5. Secrets — a scan and a repeat run after the exclusions (the skill `untrusted-code`); check that the excluded files contain none of the expected sources of questions, otherwise the set and the snapshot diverge.
6. An old snapshot is moved aside before a rebuild; the time suffix — to seconds, otherwise two builds of one minute fold into one another.
7. Confirm readiness with your own control search over the snapshot (open the copy of the database and find a known record), not by the report of the executor; to the owner — "the snapshot is assembled and checked", without a promise about the results of someone else's run.

## What not to do

- Do not hand out live databases "read-only" instead of a snapshot: read-only mounting protects from writing, not from reading everything that lies in the same directory.
- Do not assemble the snapshot in the Obsidian vault: it is one-off material, its place is the directory of the stand.
- Do not retell the numbers of the snapshot from memory: the counters are taken from the manifest that lies next to it.
