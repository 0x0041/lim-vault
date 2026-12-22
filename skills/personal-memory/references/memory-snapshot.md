# A memory snapshot for the outside

Use it when memory is needed outside its home: a test stand with another memory system, an outside executor, another system that needs real data for a check. The rule: an agreed snapshot leaves, never access to the live stores. This is personal data, so agree with the owner on what goes and to whom. How to isolate the receiving side: skill `untrusted-code` in `lim-guard`.

## What goes in

| Layer | Form | Why |
|---|---|---|
| Facts in force | one file per fact and `facts.jsonl` | what the memory answers now |
| Withdrawn facts | a separate folder, "Status: no longer valid" in the header | returning one is a precision defect, not a hit |
| Documents | exactly the active files of the qmd index, by collection | otherwise the stand is measured on data the search never sees |
| Question set | questions, negatives, baseline, the map from expectation to source | outside, nobody can reconstruct what counted as a hit |
| Manifest | files, bytes, sha256, counts per collection, the list of exclusions | acceptance and repeatability |

## Procedure

1. Open the sources read-only: `file:<path>?mode=ro` for databases.
2. Take the list of documents from the index, not from the folders. A walk brings in deleted and unindexed files.
3. Copy a database with its own backup command, then switch the copy to a single-file journal mode. Without its `-wal` and `-shm` files a copy may not open read-only.
4. Every expectation must resolve to a path in the snapshot. Otherwise the snapshot is not ready.
5. Scan for secrets, exclude, scan again. Check that no excluded file is an expected source of a question.
6. Move an older snapshot aside before rebuilding. Put seconds into the name, or two builds of one minute fold into each other.
7. Confirm readiness by your own search in the copy. Say "the snapshot is built and checked"; do not promise results of somebody else's run.

## Another memory system on the stand

- The stand imports the snapshot itself; the live memory stays read-only. The owner puts the model key into the stand's configuration; the agent neither reads nor prints it.
- If a provider seems to accept only cloud embeddings, look for an OpenAI-compatible base URL setting; it may be an environment variable and not a configuration field. "Connection refused" on the local port often means the variable has another name than you assumed.
- Another embedding model has another vector size. Create the store anew, move the old one aside, import again and fill in the vectors. Confirm with "N of N, 0 errors".
- Record files that failed to import. "All but one" must not be rounded to "all".
- Compare with a measurement of the live system made on the same day and the same set. Memory changes within days, and an old baseline measures that change, not the difference between systems.
- Say which side had tuned settings. A tuned system against another one with defaults is not a comparison of designs.

## What not to do

- Do not hand out live databases "read-only". That protects from writing, not from reading everything else in the folder.
- Do not build the snapshot inside the vault: it would be indexed and mirrored to the backups.
- Do not quote its counts from memory. Take them from the manifest.
