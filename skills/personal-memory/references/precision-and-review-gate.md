# Relevance floor, document search, doctor, review gate

The association-graph plugin (`~/.hermes/plugins/<assoc-graph>`). The code of the plugin is loaded by the gateway: after an edit — "Restart gateway" (the owner's button), otherwise the tool in the session works on the old code while the measurement runs on the new.

## The lower relevance floor for recall

- The candidates of `recall` (`<package>/core.py`) are scored by the local reranker (`<package>/relevance.py`) before truncation: a pool of up to 20 seeds and 20 graph neighbors → scoring → the cut below the floor → the top places in the native order with the next survivor pulled up. Among the survivors the order is not re-sorted.
- Floors per source: seeds 0.02; graph neighbors 0.03; documents 0.30; sessions 0.30. The defaults — in the code; an override — `~/.hermes/<assoc-graph>/relevance.json` (the keys `seeds`, `graph`, `qmd`, `sessions`, `endpoint`, `enabled`).
- Output fields: `relevance` on every entry; `nothing_found: true` when not one fact or document survived; `sessions` — a separate list, not a hit; `relevance_filter` — `on` / `off` / `unavailable`; `floors` — the applied floors; `warning`.
- The reranker is unavailable (connection, timeout, invalid JSON) — the output without a cut, `relevance: null`, `relevance_filter: unavailable`. This is not "filtered" — say so.
- The values were taken from data, not by eye. Recalculation: collect the candidates before truncation for all questions of the measurement, score them with the reranker, label TRUE / FALSE by the expectations of the question, choose the floor where no false facts or documents remain on the negatives while the loss of hits is minimal. The margin between the maximum of the false and the minimum of the true shows fragility: documents have a wide one, facts none — some true records score at the level of noise.
- The status of a record is not relevance. A withdrawn record ("Status: no longer valid") comes to a question about the current state with a high score; check the status by the text of the record.

## Document search for work

`doc-search '<query>' [-c <collection>] [-n <5>] [--json]`: `qmd search` up to 20 candidates → rerank → the cut below the document floor → the top ones. Nothing survived — "NOTHING FOUND (below floor <value>: <count>)", code 0. Code 2 — qmd is unavailable. Code 3 — the reranker or the index is unavailable: the output without a cut with the mark "filter unavailable". `qmd search` directly — the exact word search without a floor: for a verbatim search, not for "what is there on the topic".

## The doctor in one pass

`memory-doctor [--quick] [--layers db,vectors,…] [--json]`; the reports `~/.hermes/logs/doctor/<time>.md` with permissions 0600 are kept in the amount of 30, a line in `~/.hermes/logs/doctor.log`.

- Layers: databases (read-only), vectors, services, document search, graph, measurement, provenance (not implemented), review, integrity, backup, negative questions.
- The measurement layer: measurement code 2 or a report older than two days — a failure; code 1 — a warning only when the cause is one — known false hits from the baseline; a new miss or a discrepancy between the report and the baseline — a failure.
- The integrity layer: code 1 — the warning "waiting for the owner to re-take the manifest"; discrepancies are closed by a review.
- `--quick` does not raise the graph or the models: the graph layer is marked "not verified", the graph file is not created and not opened for writing.

## The review gate for core edits

`memory-review begin | diff --out <file> | done --expect <sha256>,… --reviewer <id> | status --json | adopt …`. The registry — `~/.hermes/<assoc-graph>/reviewed.json`.

- `begin` takes the baseline; a repeat `begin` switches the current baseline — do not call it while the previous diff is not closed.
- The initial state of files that existed before the first `begin`: `adopt --expect <hashes> --reviewer <id>` — only the matching hashes go into the registry; `adopt --note <text>` — only while the registry is empty, with the reviewer `bootstrap`. Both forms refuse when there is an active baseline with an unaccepted diff.
- `diff` is written last: a diff with code 2 leaves nothing for `done`.
- `done --expect` accepts only the whole unaccepted diff as one list — every changed and every new file; an incomplete list — a refusal ("the hash on disk now does not match --expect: …" lists the missing ones), the registry is not written. Files of different reviewers are closed with one call: in `--reviewer` list who reviewed what. A new plugin is added to `CORE_DIRS` (`<package>/review.py`) in the same pass as the plugin itself — otherwise it lives without review records.
- `status` exits with code 1 when there are unaccepted edits or a deleted core file outside the flow begin → diff.
- The baseline of the measurement is tracked as data: in `status` — a warning, in `diff` — only the changes of the baseline sets.

## The recall measurement

`sh <assoc-graph>/eval/eval.sh`: 25 ordinary and 14 negative questions; code 0 — passed, 1 — regression, 2 — the measurement is broken. The tests of the measurement — `cd eval && python3 -m unittest test_eval` (the file lives in `eval/`, not in `tests/`). The baseline `eval/baseline.json` is protected by a control hash of the sets: one edited by hand — code 2; disappearing ids of questions or truncated negatives — code 2. Only a run with code 0 writes the baseline; the old one is moved to `eval/baseline-history/` with `mv`.
