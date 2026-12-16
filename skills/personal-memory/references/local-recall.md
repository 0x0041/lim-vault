# Local automatic recall

## Provider configuration

The `holographic` memory provider (from the plugin catalog, pinned to a fixed commit), enabled in `plugins.enabled`, `memory.provider: holographic`. The settings live in `config.yaml` under `plugins.hermes-memory-store`; change them only with `hermes config set plugins.hermes-memory-store.<key> <value>`.

| Key | Value | Why |
|---|---|---|
| `scope` | `profile` | a personal database of the profile; `user` / `chat` — only after isolation has been verified |
| `auto_extract` | `true` | extract preferences / decisions from the owner's words automatically |
| `mirror_memory_writes` | `false` | do not duplicate the short built-in memory |
| `cron_writes` | `false` | service jobs do not create personal facts |
| `embeddings` | `on` | search by meaning |
| `embedding_url` | `http://127.0.0.1:11434/v1` | local Ollama |
| `embedding_model` | `embeddinggemma` | validated on paraphrased questions |
| `embedding_key_env` | a deliberately unset name | an empty name falls back to `OPENAI_API_KEY` and sends the key to the wrong place |
| `embedding_min_score` | `0.4` | the starting threshold; calibrate on your own corpus |
| `embedding_timeout` | `6` | seconds per request |
| `embedding_prefetch_facts` | `1` | facts recalled by meaning only, before the answer |
| `recall_source` | `short` | the prompt shows the date and the author of the record |

The database: `~/.hermes/memory_store.db` (plain text, `history_schema` 1). Meaning search needs `numpy` in the environment of Hermes. `hermes plugins install --yes-deps` builds a NEW dependency environment under `~/.hermes/installs/<id>/environments/`, while the running processes (gateway, dashboard) stay on the old one — that is why a probe with the old python says `unavailable: numpy is not installed` although everything is installed. The current environment is in `~/.hermes/installs/<id>/facts.json` → `packages.venv.environment`; run probes and `scripts/import_facts.py` with its `venv/bin/python`; what needs the restart is the gateway itself: restarting the app does not touch it (the PID does not change). In the app — Command Center → "System" → "Restart gateway" (the gateway indicator in the status bar opens this section); after the restart the gateway starts as a new process and picks up the new environment. `/restart` in chat is a command of the chat platforms; for the app the button is intended.

Bulk import of facts — `scripts/import_facts.py` (JSON → `fact_store add` through the handler of the provider, no LLM). Vectors in a session are computed after the turn; a migration has no turn, so the script backfills them itself after writing (`_catch_up_vectors` until `waiting: 0`) — otherwise `stats` shows `waiting > 0` and meaning search over the new facts silently does not work.

## Reranker, documents, graph

Layers above the facts. All components are local, the models live on the internal disk (`$HOME/.cache/qmd/models`, `$HOME/.ollama/models`), so an external drive is not needed for work: it is connected temporarily and serves only for backups. Without the embedding server meaning search turns off; words, documents and history remain.

- **Fact reranking.** `rerank: true`, `rerank_url http://127.0.0.1:8188/v1/rerank`, `rerank_model qwen3-reranker-0.6b`. The server — `llama-server --reranking` (brew `llama.cpp`) under a launchd service; the GGUF model in `$HOME/.cache/qmd/models/` (after a restart of the service it loads for about a minute — `/health` does not answer at once). Without the server the provider answers without re-sorting. The check in two steps: `curl -s http://127.0.0.1:8188/health` — only that the server is alive; that the provider really calls it, the log of the server does not show (it has no lines of requests), and `fact_store stats` may return an empty `rerank` while the reranker works. Raise the provider with `logging.DEBUG` and look for the line `rescore search: answered: #<id>=<score>` — the relevant fact must come first.
- **Documents (qmd).** qmd (`npm i -g @tobilu/qmd`), the index `$HOME/.cache/qmd/index.sqlite`, the collections and their contexts — `$HOME/.config/qmd/index.yml` (paths are edited right in it, then `qmd update` and `launchctl kickstart -k gui/$(id -u)/<mcp-service-label>`), the models — `$HOME/.cache/qmd/models/`. The documents of the assistant live in Obsidian: the workspace folder — the working directory for documents, except scripts and code; the archive of the previous system — `archive`, the materials — `library`. The collection `obsidian` has `ignore` on these two folders so that there are no duplicates; do not rename the collections — the nodes of the graph are bound to the names. The MCP daemon — a launchd service on `127.0.0.1:8181/mcp`, registered in Hermes as `mcp_servers.qmd`. Index update: `qmd update && qmd embed`; the check — `qmd status` (files per collection, the number of vectors).
  - Collection: `qmd collection add <path> --name <name>` — the path first; with the reverse order the name is taken as the path (`Collection path does not exist`).
  - Query: all words at once with a stem (`memor*`) or one word per call — qmd does not parse `OR` between words and silently returns nothing.
  - Always name the collection (`-c`): in the shared index long journals crowd out short notes.
- **The association graph.** The association-graph plugin (`~/.hermes/plugins/<assoc-graph>`; the design, the weights and the settings — in its `README.md`), the database `~/.hermes/<assoc-graph>/graph.db`, works without numpy. What to account for in the setup:
  - each entity keeps only its strongest documents and sessions (`entity_doc_top`): otherwise a hub such as "the owner" splits the stream into hundreds of weak mentions, and the entity's own facts do not surface;
  - in traversal the weight of an edge is squared — a strong link (an entity, an explicit reference) prevails over a multitude of weak mentions;
  - LLM extraction of edges is absent on purpose: automatic extraction was the main source of garbage in the previous memory; the links are either deterministic or placed with `assoc_link`;
  - the background rebuild — not more often than once per `rebuild_cooldown_sec` (300 s): in a live session the number of messages changes every turn.

## Acceptance checks

1. `hermes memory status` — the provider `holographic`, the status `available`.
2. In a new session (read-only): `fact_store {action: stats}` — `facts`, `facts_with_vector`, `search_by_meaning.status: ready`, `waiting: 0`. If `unavailable: numpy is not installed` — the environment was not restarted or the dependencies are not installed.
3. Ask, in other words and in the working language, what is recorded: "which browser do I use" → finds the fact about the browser; "may <project> be published" → finds the recorded condition.
4. An irrelevant question and a greeting must not pull out personal facts. A small database (~50 facts) may miss by meaning — this is expected, check by words.
5. Turn off the embedding server (`ollama stop` or stop the service) and check: there is an answer by words, `stats` shows `search_by_meaning.status` ≠ `ready`. Turn the server back on.
6. After choosing the provider — `hermes memory status`, then a new session, then the target chat. Synthetic test data do not go into the working database.

## The recall measurement

`sh <assoc-graph>/eval/eval.sh` → `eval/eval-report.md`; the questions — `eval/questions.tsv`, the expectation in the line `note:<file stem>`, `fact:<id>` or `doc:<collection>/<path>`, several — through `;`; a line with "known miss" in the comment does not count. When you change a threshold, a weight or the logic of the search — run before and after and write the numbers here.

The reference level for a set of 25 questions and 14 negatives with exit code 0: direct seeds, with graph expansion, documents, false hits 0 — the concrete numbers are in the baseline written by the last passing run. Between runs the numbers drift by a few points — the session grows and the graph rebuilds; compare adjacent runs, not a recorded value.

## Recall precision: the relevance floor and the statuses of records

- **Derive the floor from data, not by eye.** Take the scores of the reranker for all candidates of the measurement — true and false — and choose the floor per source between the maximum of the false and the minimum of the true. Documents have a wide corridor, facts almost none. A set of negative questions is mandatory: without it "found" and "not found" look the same.
- **First the cut, then the top ones with the next survivor pulled up;** the native order among the survivors is not re-sorted by the score — otherwise the numbers of the measurement do not reproduce.
- **Sessions and withdrawn records — separate lists, they never make a "found".** A session that started with a greeting is honestly relevant to a greeting question; a withdrawn record is honestly relevant to a question about a former state.
- **The status of a record is a separate property, not cured by relevance.** The markers "Status: no longer valid / withdrawn" and the catalog of withdrawn records take the record out of the results; "candidate" stays in the results with the mark "not confirmed".
- **An unavailable reranker — an explicit mark in the output,** not a silent "zero false hits"; the measurement in this case exits with the code "broken".
- **The document path — the same filter in the working command** (`doc-search`): a pure word search gives false hits on negative questions.
- **Acceptance — only by your own run.** The hashes and tests of a subagent are a claim: compare the hashes with the disk, run the tests and the measurement yourself. The baseline is written only by a run with code 0; a baseline from a failed run hides a regression.
- **The review gate:** `begin` — once per pass (a repeat switches the baseline and breaks the acceptance), then `diff` → an independent reviewer → `done --expect`. Removing a file inside the Hermes home — only `mv`: deletion inside the home is closed by the guard.

## Privacy and degradation

- Local embeddings do not take the main cloud model offline: the recalled facts enter its request.
- When the endpoint is unavailable a lexical fallback turns on — the answer looks normal, so check `stats`, otherwise the loss of meaning search is hidden.
- `forget` clears the record and its versions in the database of the provider, but not the transcripts, the archive of originals, the library copies and the `hermes backup` archives. For a complete erasure first enumerate these stores and agree on the scope.
- An allowlist of the sender in a group chat does not by itself prove that a message of the owner is safe for the shared memory of the profile: personal recollections — only in the personal circuit.

## Maintenance

- Services: `launchctl list | grep <label-prefix>` — the reranker, the qmd daemon, the backup job; MCP answers `405` to GET — this is normal.
- Backup: the backup script. `hermes backup --quick` ignores the flag `-o` and writes `~/.hermes/state-snapshots/<ts>/`; an archive is created only by the full `hermes backup -o <zip>`. Therefore the script makes a snapshot, mirrors the directory of snapshots and a copy of the Obsidian vault (`obsidian-vault/<date>/`, 14 days) to the external drive and checks the copies (`pragma quick_check` for the databases, `unzip -tq` for the archive); when you edit the script — run it by hand and look at the last line of `~/.hermes/logs/backup.log`.
- Scripts under launchd do not inherit the PATH of the shell: find the binary by explicit candidates (`command -v`, then known absolute paths), otherwise the night job falls over not finding the binary.
