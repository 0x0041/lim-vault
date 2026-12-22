---
name: personal-memory
description: "Use when recalling, saving, checking or fixing memory."
version: 0.2.0
author: lim-vault contributors
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [memory, recall, facts, provenance, migration, handoff, journal, measurement]
    related_skills: [hermes-agent, obsidian, task-conveyor, research-report, untrusted-code]
---

# Personal Memory

**The owner** is the person the assistant works for; **the assistant** is the agent that keeps the memory. `<workspace>` is the assistant's folder inside the Obsidian vault `<vault>`.

This skill was written for a full Lim Stack installation. A layer you do not have is simply skipped. What the names below stand for:

| Name in this skill | What it is | Where it comes from |
|---|---|---|
| `doc-search` | reranked document search with a relevance floor | `lim-graph`, `scripts/lim-docs` |
| `memory-doctor`, `memory-review` | one-pass check of the stack; review gate for core edits | this repository, `scripts/lim-memory-doctor` and `scripts/lim-memory-review`; both need `lim-graph` |
| `assoc_*` tools, the measurement | association graph and its `eval/` folder | `lim-graph` |
| the journal plugin, the guard, the conveyor | turn log, protection of files and commands, delegation by card | `lim-journal`, `lim-guard`, `lim-conveyor` (with the skill `task-conveyor`) |
| skills `research-report`, `night-mode`, `untrusted-code` | research, unattended work, running foreign code | `lim-skills` (the first two), `lim-guard` (the last) |
| `jobs` (`status`, `pause`, `resume`) | control of background jobs | not included: use your scheduler |

## When to Use

- The owner asks to recall, remember, correct or forget something, or asks "what do you know about me".
- A conversation produced a lasting preference or decision.
- The owner asks to check, repair, rebuild or describe the memory: run "Check the stack" first, then report.

Not every remark is a fact. A one-off instruction, its execution and a single-use choice stay in the session history.

## Stores

| Layer | Where | What goes there | Limit |
|---|---|---|---|
| Profile card | `memories/USER.md` through the `memory` tool | rules for working with the owner, needed in almost every conversation | 1375 characters; always in the prompt |
| General notes | `memories/MEMORY.md` through `memory` | environment and conventions | 2200 characters; always in the prompt |
| Facts | `fact_store` (the `holographic` provider, `~/.hermes/memory_store.db`) | decisions, preferences, projects, tools, with origin and date | up to 1000 characters per fact |
| Episodes | `session_search` | exact wording, tool calls, results | facts do not replace the original history |
| Documents | qmd: `doc-search '<query>' -c <collection>` for content, `qmd search "<words>" -c <collection>` for exact words | the vault, the archive of an earlier system, the library, each in its own collection | verbatim exports are not indexed: use `search_files`; a new file is found only after `qmd update` |
| Associations | `assoc_recall`, `assoc_neighbors` | what is connected to what and why | derived; rebuilds itself. Only explicit links (`assoc_link`) are written by hand |
| Ways of working | skills (`skill_manage`) | proven procedures | loaded by description |
| State of work | `todo_list`, the kanban board | what is active and not closed | a closed task does not become memory |
| The assistant's documents | `<workspace>/` | system descriptions, reports, plans, the journal | entry point: `<workspace>/README.md` |
| Handoff | the day's journal; for a task longer than one session, its file in `<workspace>/tasks/` | what is in progress, what waits for the owner | no shared handoff file: parallel sessions would overwrite it |

Where to write: a rule about working with the owner goes to the card; a decision or a fact with a history to `fact_store`; a way of working to a skill; material to the vault; unfinished work to `todo_list` or the board. Do not keep one fact in two places without need.

## Recall

1. The card and `MEMORY.md` are already in the prompt. Start there.
2. Facts: `fact_store {action: search, query, explain: true}`; a person or a thing: `probe {entity}`; the state on a date: `search {query, as_of: YYYY-MM-DD}`.
3. Documents and everything together: `assoc_recall {query}`. Read its flags:
   - `relevance` is the score of an entry; entries below the floor are already gone;
   - `nothing_found: true` means that no fact or document survived, an honest "not found". Sessions come as a separate list and are not a hit;
   - `relevance_filter: unavailable` or a `degraded` mark means a channel was down. Do not present such output as filtered or complete.
4. "How is this connected", "how was it done before", a thin result: `assoc_recall` with `depth: 3-4`, or `assoc_neighbors {node: "entity:<name>"}`.
5. No hit: ask again in other words, a synonym, a term, the other alphabet. Word search does not cross alphabets: a name typed in one script does not find a note that spells it in another. Then try one collection alone (`qmd vsearch '<question>' -c <collection>`): in a merged result, journals and raw research material crowd out a short working note.
6. Still nothing: say "I did not find it in memory", not "it never happened". The stores are incomplete, and a flat denial falls at the first find.
7. Say "I remember" only after these steps.

What was found is a candidate until checked against its source. Relevance does not show status: a withdrawn record answers a question about today as confidently as an active one, so read the status line in the record. Keep apart a historical record, a confirmed current fact, an inference and an outdated one. A recorded opinion of the owner is context, not a conclusion you must agree with: if you disagree, present both.

## Link

When the owner names a connection, or you verified one, record it: `assoc_link {src, dst, relation, note, origin}`. Nodes: `fact#<id>`, `entity:<name>`, `doc:<collection>/<path>`, `session:<id>`. Relations: `used_for, depends_on, part_of, alternative_to, caused_by, learned_from, same_as, related_to`. This is the only part of the graph that does not rebuild itself; undo a mistake with `assoc_unlink`.

## Remember

1. Choose the store.
2. Write one declarative sentence: who, what, when.
3. `fact_store {action: add, content, origin, category, keywords, valid_from}`:
   - `origin`: `said` (the owner's words), `confirmed` (your inference, the owner agreed), `inferred` (nobody confirmed). Always set it; without it the fact stays "unknown".
   - `category`: `user_pref`, `project`, `tool`, `general`.
   - `keywords`: 3-8 words that are not in the text, such as synonyms, a broader term, the equivalent in the other working language. They find the fact when the question uses other words.
   - `valid_from`: only a date known from the message, never a guess. The store compares it with its own clock: shortly after local midnight "today" may count as the future and be refused. Then leave the field out and name the date in the text.
4. Read the answer: similar facts, possible conflicts, earlier versions. Decide which one is in force and close the other.
5. Check with a search in other words. Automatic extraction is late and incomplete: on an explicit "remember" always call the tool.

Do not record guesses about the owner's feelings or motives as truth. Secrets, tokens, passwords and keys stay out of memory; `fact_store` refuses some of them by shape, which is not a guarantee.

## Correct, close, forget

Find the `fact_id` with `search`, then:

- `change {fact_id, content, valid_from?, keywords?}`: it became different;
- `end {fact_id, valid_to?}`: no longer true, nothing replaces it;
- `correct {fact_id, content?, keywords?}`: it was wrong from the start. A same-day fix goes here too: `change` is refused when `valid_from` is not later than the start of the current version;
- `merge`: join duplicates. It is refused when the copy says "not" or "without" and the kept record does not; write that detail into the kept record first, or pass `accept_loss: true` and tell the owner what went into history;
- `revert {fact_id}`: undo the last change; `history {fact_id}`: every version.

Rules:

- New text drops the old keywords (`keywords_cleared: N` in the answer). Return them in the same pass, otherwise the edit hides the fact from every question asked in other words.
- Set `origin` in every edit and look at `source` afterwards: imported facts may keep "unknown".
- Leave no active record that contradicts another.
- The card is edited in `USER.md` itself. When it overflows, merge close lines and drop the outdated.
- "Forget": find the exact fact, `forget {fact_id}`, verify with `search` and `history`, delete the card line if there is one. Say exactly what was erased: the record, its versions and its vector, but not session transcripts, backups, exports or copies made by other tools.

## What is recorded about the owner

1. `fact_store {action: export}` or `list` for facts; the card and `MEMORY.md` from the prompt.
2. Group them; give each a date and a mark: `[O]` the owner's words or confirmation, `[A]` the assistant's own inference. "You said" and "I concluded" are different sentences.
3. Offer to correct, forget or pin. Change nothing without the owner's word.
4. Show only what the tools returned, in up to 30-40 lines. No additions from general knowledge.

Records imported from an earlier system may use other names for the owner and the assistant. Read them as the current ones; do not rewrite old records for the sake of a name.

## Check the stack

After every rebuild, and when the owner asks. Use the live tools of the session, not earlier records:

1. `fact_store {action: stats}`: `search_by_meaning.status: ready`, `waiting: 0`, vectors for all facts.
2. `qmd status`: files and vectors per collection, nothing pending; a control search for a known note.
3. `session_search`: a known remark.
4. `assoc_stats`: `stale: false`, `dangling_links: 0`; a control `assoc_recall`.
5. Services, the reranker's health address, the last line of the backup log.
6. The integrity check of the guard, if installed. A list of changed files is something to explain; only the owner renews the manifest.

`memory-doctor` does most of this in one run (`--quick` skips the models and the graph): code 0 green, 1 a failure, 2 the doctor itself could not run. A layer nobody checked live is reported as "not verified".

Report on the session's own tools, not on a provider started in a separate process: that one gets a new environment and says `ready` while the gateway still runs on the old one. After a plugin or environment change the gateway itself must be restarted; restarting the app is not enough. Do not restart it from a working turn, because the turn dies with it.

## No measurement, no green

After any change to the provider, index, graph, reranker or write rules, run the evaluation set (`eval/eval.sh` of `lim-graph`) and note the numbers in the journal. Code 0 passed; 1 regression; 2 the measurement itself is broken. A broken measurement is a failure, not a missing detail. How to run it, read it and build the question set: `references/precision-and-review-gate.md`.

**Is the number honest?** Check from scratch before quoting it:

- **Nothing degraded.** A run in which some questions lost a channel or were scored on another scale does not count, however good it looks.
- **Quiet index.** An index update during the run changes both the numbers and the time.
- **Same set on both ends.** Before/after is a comparison only on the same questions and the same baseline. New set: measure both ends again.
- **Number with its denominator.** Each channel is counted over its own subset; two rows of one table in one sentence read as a contradiction. Split the total by where the questions came from: real ones, paraphrases of documents, paraphrases of facts.
- **Two matching runs in a row** confirm a number. More are justified only while it moves.
- **The set is not in the index.** If the text of a question sits in an indexed note, the question finds itself.
- **False hits are defects.** Do not soften their definition and do not narrow the channels to improve an average.
- **One number everywhere.** Update every document that quotes it in the same pass.

A set built from paraphrases of your own records is optimistic by construction. Say so when you quote it; the honest test is fresh questions in the owner's own words, part of them kept away from tuning.

### Do not fit to a single case

A rule or a threshold taken from one or two examples is not an improvement. It fails on the next question of the same kind, and the old set will not show it, because the set has seen the fix.

- Repair the channel, not the question. A route added for one question, slang in a synonym list, a separate threshold for one short note: that is fitting, take it out.
- A rule needs two or three independent cases, and is accepted on data that took no part in making it.
- A threshold comes from the distribution of true and false scores. Before arguing about its look, run `scripts/floor_sweep.py`: on a flat stretch the hits are the same and the rule about false hits decides. A threshold that rests on one negative is a fit to that negative; call it that.
- Remove patch-like rules one at a time and measure. If nothing is lost, the rule served only its own case.

### Take a miss apart by level

"Searches badly" is not a finding. Name the level where the expected record was lost, because the repair differs:

- **L0, not searchable:** no vector, a pending document, a file outside the collection. Repair the index.
- **L1, never reached the reranker:** wrong route, a full candidate pool, words that neither channel matched. Repair candidate collection.
- **L2, scored but cut by the floor:** usually the wrong piece of the document was scored, or the model is too weak. Repair the text or the model, not the floor.

First make sure that the expectation itself is still valid: a question that expects a closed fact is right to miss.

## Documents

The workspace holds the assistant's documents; scripts and code live next to the system. Whatever changes in the system, its description changes in the same pass.

- A report, a note, a file handed over by the owner goes into `<workspace>/`, never into hidden folders of the agent. Temporary files go to the scratch directory. A new folder gets a line in the map of `README.md`.
- The owner's own folders are not touched without a request.
- A research report is a folder `<workspace>/research/YYYY-MM-DD-<topic>/`; its plan is applied only after the owner's "yes".
- After writing, run `qmd update` and check that the file is found.
- A task the owner puts aside becomes `<workspace>/tasks/YYYY-MM-DD-<topic>.md`: status and condition in the header, the owner's wording, what exists, what is missing. No design and no work before the owner's word. If it has a card on the board, the note and the card name each other.

## Handoff between sessions

Three streams stay apart: knowledge goes into memory, the state of work into the task file, a change of owner into a line of the snapshot.

A **task file** is opened when a task outlives one session: a state snapshot, rewritten in full, about forty lines, and an append-only history. Template and session tag: `references/handoff.md`. For an **epic on the board** the state lives on the card (`hermes kanban show <id>`); the file keeps the statement, materials and history.

1. **Start by checking.** Read the snapshot, run the command in its "Check" field, only then start new work.
2. **Read it back.** Open with two or three lines on how you understood the state. If it disagrees with the records or the request, ask.
3. **One owner.** Do not take a task with a live owner. Taking over a stale one is a line in the history and a new owner in the snapshot, with the write zone of each.
4. **Shared files are append-only.** Never rewrite another session's lines; a correction is a new line with time and tag.
5. **Save before a long move and before compaction.** Exact paths, commands, hashes and subagent ids go into the file, not only into the context: a finished subagent can be continued only by its id.
6. **Update at milestones,** not from memory at the end.
7. **The successor reads the primary record,** not a retelling. Write down decisions and assumptions, not only results.
8. **A topic another session is working on right now:** read the end of today's turn log before analysing. Add what is missing from its picture instead of repeating it, and do not offer again what the owner has already declined there.

### Two executors on one task

- Look for a live second writer even when no record names one: recent modification times of the files in the task, fresh logs, running processes. Changed minutes ago means somebody is working. Do not write; record the conflict on the card, wait for silence, then verify with your own run and hashes.
- Give each executor a write zone by file and say what the other must not touch. Before each write to a shared file, the executor looks at its modification time; if somebody else changed it, it stops and reports.
- Re-read the snapshot before acting on something shared (a repository, a card, the live configuration), not only at the start. The owner or the method may have changed during your long turn.
- A long blocking delegation makes you blind: before starting it check the shared files, after it compare hashes with the report.
- The one who only waits should become the independent checker: own tests, own hashes, findings as a comment, then close the turn. Waiting holds the slot and blocks other work.

## Journal

One file per day, `<workspace>/journal/YYYY-MM-DD.md`, with `## Day summary`, `## Tasks`, `## Open`, `## Turn log`.

- A task gets `### Title — in progress` and timed marks `**HH:MM** — …`. Record what will be worth reading in a month, not every tool call.
- Closing it: a status in the heading (`done`, `waiting for the owner`, `parked`, `dropped`) and a `**Result:**` line with links.
- Open items are `- [ ]` under `## Open`. At the end of the day write a summary of three to six lines.
- `## Turn log` is written by the journal plugin. Do not append to it by hand unless the plugin is down.
- Take the time from `date` when writing; over a long turn an estimate drifts by minutes, after compaction by tens of minutes. Take the time of a past event from a log.
- Re-read the file before editing: another session may be writing to it. No secrets; the owner's words briefly.

## Skills

- A lesson after a correction goes into the skill itself, under `## Lessons` or `## Pitfalls`, as a rule with its reason.
- If you changed a skill on your own initiative, say so in the report. Archive what is outdated; erase only on the owner's word.
- Review the skills about once a month by the usage counter (`skills/.usage.json`) and give the owner a short list that can be undone.

## Modifying the system

Memory core (provider, graph and journal plugins, import, database schemas): one component per pass.

1. Snapshot: `hermes backup --quick`.
2. Pause background jobs.
3. Edit one component.
4. Syntax and unit tests, with the interpreter of the Hermes environment; the system `python3` may be older and fail for its own reasons.
5. Check the stack and run the measurement.
6. A trial session with control questions and records.
7. Resume the jobs and note it in the journal. If it did not work, roll back to the snapshot.

A pause must not outlive the session. Text of a skill or a document does not need this procedure.

**Delegation and review.** A larger edit goes to a builder subagent with a written brief; continue the same builder for follow-ups, because it remembers its measurements. The gate: `memory-review begin`, edit, `diff --out <file>`, an independent reviewer, `done --expect <hashes> --reviewer <id>`. Do not repeat `begin` in the middle: it switches the baseline. A report is a claim: read the code, compare hashes with the disk, repeat the tests and the live run yourself.

**Long runs.** Start calibrations and full measurements as background processes with a notification. While one is going, do not change the live configuration, the index or the notes; a chain of runs is several processes, so do not change the code between its links either. Put a candidate configuration in the scratch directory and apply it afterwards. Runs started from the gateway die when it restarts: check `ps`, and restart the whole chain, not its second half.

## Pitfalls

- **Search by meaning can switch off silently.** When the embedding service is down, word search still answers and the reply looks normal. Look at `stats` and at the `degraded` mark, not only at the fact of an answer.
- **"Too many requests" is a queue, not an outage.** Keep parallel calls below the limit you measured, wait for the pause the provider names, ask again. Switching the channel off for a minute spoils every question of that minute.
- **`qmd vsearch` failing under load is usually time.** It expands one question into several vector queries and sends them in turn. Probe with `scripts/vsearch-load-probe.sh`; read the end of stderr, not its first line.
- **A document can lose its vector after `qmd update`.** Look at pending documents in `qmd status` and run `qmd embed`; until it is done, vector search may refuse to work at all. Do not start an update while another session rebuilds the index.
- **qmd cuts documents by size,** so a chunk can start or end in the middle of a sentence. Meaningful chunks must be prepared before the text reaches qmd, by headings and paragraphs. Measure with `scripts/chunk-audit.mjs`. Never feed the generated pieces back in as sources.
- **Cut text at a sentence or paragraph end,** not at a character count: the limit is a guide, the boundary is the nearest end before it. Do not split a word, number, date, path, link or heading.
- **qmd does not understand `OR` between words.** Give all words at once or one word per call; prefixes work (`memor*`).
- **A new model, a new chunk size or a new set of indexed documents changes the score scale.** Calibrate the floors again before measuring: `references/model-upgrades.md`.
- **What helps true records also lifts false ones.** Try any change of the text shown to the reranker on the negative questions, not only on those it was made for.
- **A remote embedding or reranking service receives the owner's personal records.** That needs an explicit "yes" to a concrete step, with the volume and the cost named. Do not change `embedding_url`, the model or the key variable otherwise: a default may send texts and an existing key to an outside service.
- **Local embeddings do not make the assistant offline.** Recalled facts enter the request of the main model. SQLite keeps the text unencrypted.
- **Records about the environment are true for their date.** Check with a tool before building on them; if they are wrong, fix the record and say so if you already relied on it.
- **Report an index backlog in files, not in chunks:** how many, whose, about what.
- **At a high hit rate a set shows only losses.** Say which difference the set can detect.
- **Old records are not standing orders.**
- **Edits by anchor:** use unique text, read each diff at once, copy the anchor from the file instead of typing it. Two edits on one repeated heading break each other. After inserting code, check that it did not land behind a `return`.
- **A changed default or retry policy breaks tests in a group:** search the tests for the old value and for counters of requests, and fix them in one pass.

## Migrating memory from another system

1. Find out which files the old system really used; tell its index from its records.
2. Make an inventory of sources and mark what was read in full.
3. Move lasting interests, preferences and decisions, not old assignments and one-off choices.
4. Keep the original date (`valid_from`) and `origin`. Do not mark archived information as newly confirmed.
5. Bulk import: `scripts/import_facts.py` sends a JSON list through the provider's own `fact_store add`, so the secret screen and the duplicate check apply. First `--dry-run`, then the real run with the python of the current Hermes environment, then read `--log`: errors, `similar`, `conflicts`.
6. Compare counters and try recall in a new session. Until then say "prepared", not "migrated".

## References and scripts

| File | Read or run it when |
|---|---|
| `references/local-recall.md` | configuring the provider, reranker, qmd and graph; acceptance checks; maintenance |
| `references/precision-and-review-gate.md` | floors, the measurement, question sets, misses, the doctor, the review gate |
| `references/model-upgrades.md` | replacing an embedding model or a reranker |
| `references/external-benchmarks.md` | measuring on a public labelled set in an isolated home |
| `references/memory-snapshot.md` | giving memory data to a test stand or another system |
| `references/handoff.md` | the task file, its template, why each rule exists |
| `scripts/import_facts.py` | bulk import of facts |
| `scripts/verify-question-set.py` | before measuring on a new or changed question set |
| `scripts/floor_sweep.py` | what a floor buys and costs, from saved calibration scores |
| `scripts/run-eval-alt-config.py` | a candidate model or floors without touching the live configuration |
| `scripts/chunk-audit.mjs` | where the installed qmd cuts documents |
| `scripts/vsearch-load-probe.sh` | how vector search behaves under parallel load |

## Verification

A record is confirmed by the tool's answer and a control search. A recollection carries a source, a date or a mark of uncertainty. A change leaves no active copy that contradicts it. If a tool is unavailable, say directly that saving is not confirmed.
