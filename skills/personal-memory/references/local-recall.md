# Recall: configuration, layers, acceptance, maintenance

## The fact provider

The `holographic` provider from the plugin catalog, pinned to a commit: `memory.provider: holographic`, enabled in `plugins.enabled`. Settings are under `plugins.hermes-memory-store`; change them with `hermes config set plugins.hermes-memory-store.<key> <value>`.

An example for a fully local setup:

| Key | Example | Why |
|---|---|---|
| `scope` | `profile` | one personal database per profile; `user` or `chat` only after isolation was verified |
| `auto_extract` | `true` | picks up preferences and decisions from the owner's words |
| `mirror_memory_writes` | `false` | does not duplicate the short built-in memory |
| `cron_writes` | `false` | service jobs do not create personal facts |
| `embeddings` | `on` | search by meaning |
| `embedding_url` | `http://127.0.0.1:11434/v1` | a local Ollama |
| `embedding_model` | `embeddinggemma` | an example; try your model on paraphrased questions in your language |
| `embedding_key_env` | a name that is deliberately not set | an empty value falls back to `OPENAI_API_KEY` and sends that key to the wrong place |
| `embedding_min_score` | `0.4` | a starting point; calibrate on your own records |
| `embedding_timeout` | `6` | seconds per request |
| `embedding_prefetch_facts` | `1` | facts recalled by meaning alone before the answer |
| `recall_source` | `short` | shows date and origin of a record in the prompt |

With a remote endpoint the same keys apply, and the texts of the facts leave the machine: see `model-upgrades.md`.

**Environment.** Search by meaning needs `numpy` in the Hermes environment. Installing plugin dependencies builds a new environment under `~/.hermes/installs/<id>/environments/`, while running processes stay on the old one. That is why a probe may say `numpy is not installed` although it is. The current environment is named in `~/.hermes/installs/<id>/facts.json` (`packages.venv.environment`). Run probes and `scripts/import_facts.py` with its `venv/bin/python`, and restart the gateway: in the app, Command Center, "System", "Restart gateway". Restarting the app does not restart it.

**Import.** Vectors are computed after a turn. A bulk import has no turn, so `scripts/import_facts.py` fills them in itself until `waiting: 0`. Without that, search by meaning silently misses the new facts.

## Layers above the facts

**Reranker.** For example `rerank: true` with `rerank_url` and `rerank_model` of a local `llama-server --reranking`. After a start the model loads for a while, so the health address does not answer at once. Health shows only that the server is alive. To see that the provider uses it, start the provider with debug logging and look for the line with the new scores: the relevant fact should come first.

**Documents (qmd).** `npm i -g @tobilu/qmd`; the index is `$HOME/.cache/qmd/index.sqlite`, the collections are in `$HOME/.config/qmd/index.yml`.

- Update: `qmd update && qmd embed`. Check: `qmd status`, nothing pending.
- `qmd collection add <path> --name <name>`: the path goes first.
- A folder that has its own collection is ignored in the main one, otherwise documents appear twice. The same happens with a folder nested in a folder of the same name. Solve it by excluding the folder from the index, not by cleaning the owner's files. Do not rename collections: graph nodes carry their names.
- Always name the collection. In a common index long journals crowd out short notes.
- Words: all at once, with prefixes (`memor*`), or one word per call. `OR` is not parsed and returns nothing.
- Vectors are an addition to words with a reranker, not a replacement. They cost far more time, because one question is expanded into several vector queries; a daemon that keeps the model in memory helps more than cutting the channel. Their results vary a little from run to run, so confirm a miss at the edge with a second run.
- qmd cuts documents by size, not by meaning. If that hurts, prepare chunks yourself by headings and paragraphs, index those, and make sure the generator refuses a folder of its own output. `scripts/chunk-audit.mjs` measures the result.

**Association graph (`lim-graph`).** Setup and weights are in its README. What to know:

- An entity keeps only its strongest documents and sessions. Otherwise a hub such as "the owner" spreads over hundreds of weak mentions, and its own facts do not surface.
- Edge weights are squared in the walk, so one strong link beats many weak ones.
- Edges are never extracted by a language model. They are derived by rule or placed with `assoc_link`; automatic extraction fills a graph with garbage.
- The background rebuild has a cooldown, because in a live session the number of messages changes every turn.

## Acceptance checks

1. `hermes memory status`: the provider is `available`.
2. A new session: `fact_store {action: stats}` shows `ready` and `waiting: 0`.
3. Ask for a recorded fact in other words, in your working language. It is found.
4. A greeting and an irrelevant question bring no personal facts.
5. Stop the embedding service: word search still answers, and `stats` no longer says `ready`. Start it again.
6. Do not put synthetic test data into the working database.

A small fact base may miss by meaning. That is expected; check by words.

The measurement, floors and question sets: `precision-and-review-gate.md`.

## Privacy and degradation

- Local embeddings do not make the assistant offline: recalled facts are part of the request to the main model.
- **Fail visibly.** A lost channel is marked in the answer (`degraded`), the lost reranker is reported as "search is limited now". Never replace a model silently by another one: floors belong to one model, and on another scale they let garbage through or cut everything.
- `forget` clears the record in the provider's database, not transcripts, archives, library copies or backups. For a complete erasure list those stores first and agree on the scope.
- An allowlist of senders in a group chat does not make a message safe for the shared memory of the profile. Personal recollections belong in the personal channel.

## Maintenance

- Know how each service is started and which model it runs. Read it from the process list and the code, not from old notes. An MCP server that answers `405` to GET is alive.
- `hermes backup --quick` writes a snapshot to `~/.hermes/state-snapshots/` and ignores `-o`; only the full `hermes backup -o <zip>` makes an archive. A backup script should verify its copies (`pragma quick_check` for databases, `unzip -tq` for archives) and finish with one line in a log.
- Keep models and data that are needed every day on the internal disk; an external one is for backups.
- Jobs started by a scheduler do not inherit the PATH of your shell. Look for programs by explicit candidates, otherwise the night job fails.
