---
name: personal-memory
description: "Use when recalling, saving, checking or fixing the owner's memory."
version: 0.1.0
author: lim-vault contributors
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [memory, recall, facts, provenance, migration, handoff, journal]
    related_skills: [hermes-agent, obsidian, untrusted-code]
---

# Personal Memory

Throughout this skill **the owner** is the person the assistant works for and **the assistant** is the agent maintaining the memory. `<workspace>` is the assistant's working folder inside the Obsidian vault (for example `<vault>/assistant/`).

Local helper scripts under `~/.hermes/scripts/` are not part of Hermes Agent; below they are named by the role they play in this setup: `jobs` (`status` / `pause` / `resume`) — control of background jobs; `memory-doctor` — a one-pass check of the stack; `memory-review` (`begin` / `diff` / `done` / `status` / `adopt`) — the review gate for core edits; `doc-search` — reranked document search over `qmd` with the document relevance floor. The published editions of these helpers: `scripts/lim-memory-doctor` and `scripts/lim-memory-review` in this repository, `scripts/lim-docs` in `lim-graph`; `jobs` is a local helper of the owner's system and is not published. Plugins are named the same way: the association graph (the `assoc_*` tools), the journal plugin, the guard plugin, the conveyor plugin.

## When to Use

When the owner asks to recall, remember, correct or forget something; asks "what do you remember about me", "what do you know about me", "show me my memory"; when a conversation produced a durable preference or decision; when the owner asks to check, repair, rebuild or describe the memory and its stack — run "Check the stack" first, then report. Do not turn every remark into a fact: a one-off instruction, its execution and a single-use choice are not facts; they stay in the session history.

## Stores

| Layer | Where | What goes there | Limit |
|---|---|---|---|
| Profile card | `memories/USER.md` through the `memory` tool | rules for working with the owner that are needed in almost every conversation | 1375 characters; always in the prompt |
| General notes | `memories/MEMORY.md` through `memory` | environment, conventions (for example where scripts and logs live) | 2200 characters; always in the prompt |
| Facts | `fact_store` (the `holographic` provider, SQLite `~/.hermes/memory_store.db`) | decisions, preferences, projects, tools — with provenance and date | up to 1000 characters per fact; search by words and by meaning |
| Episodes | `session_search` | exact wording, tool calls, results (every Hermes session since search was enabled) | semantic memory does not replace the original history |
| Documents and archive | qmd (BM25 + vectors + rerank, all local). Content search — `doc-search '<query>' -c <collection>` through `terminal` (rerank and the relevance floor); exact word search without the floor — `qmd search "<words>" -c <collection> -n 5 --format json` | Obsidian (collection `obsidian`); the archive of the previous assistant system — notes `archive-notes`, summaries `archive-summaries`, session logs `archive-sessions` under `<workspace>/archive/`; the library `<workspace>/library/` — all inside the vault `<vault>/` | the verbatim layer `<workspace>/archive/raw` (jsonl) is not indexed — search it with `search_files`; the collection `obsidian` does not index `<workspace>/archive` and `<workspace>/library` — they have their own collections; new files reach the index after `qmd update` |
| Associations | `assoc_recall`, `assoc_neighbors` (the association-graph plugin) | "what is connected to what and why": a graph of facts ↔ entities ↔ documents ↔ sessions; explicit links — `assoc_link` | a derived layer; rebuilds itself, `assoc_rebuild` — by hand |
| Ways of working | skills (`skill_manage`) | proven procedures | loaded by description |
| State of work | `todo_list`, kanban | active assignments, what is not closed | a closed task does not become memory |
| The assistant's documents | Obsidian vault, `<workspace>/` (collection `obsidian`) | system descriptions, reports, plans, the journal — the assistant's working directory | maintain always; entry point — `<workspace>/README.md` |
| The owner's notes | Obsidian vault (collection `obsidian`) | their documents, reports, plans | written by the owner; by the assistant only on request |
| Handoff of state | the day's journal in Obsidian (timed entries and the "Open" section); for a task longer than one session — its file under `<workspace>/tasks/` (a state snapshot and a move history); details of past sessions — `session_search` | what is in progress, what is open, what waits for the owner; where each task stands | update as you go. **There is no shared handoff file:** parallel sessions would overwrite it; rules — the section "Handoff between sessions" |

Write routing: a rule about working with the owner → the profile card; a decision or a fact with a history → `fact_store`; a way of working → a skill; an episode → the history (written by itself); material → Obsidian; unfinished work → `todo_list` / kanban. Do not duplicate one fact into the card and into `fact_store` without need.

## Recall

1. The profile card and `MEMORY.md` are already in the prompt — start with them.
2. Facts: `fact_store {action: search, query, explain: true}`; for a person or a thing — `probe {entity}`; for what was true on a date — `search {query, as_of: YYYY-MM-DD}`.
3. Documents and materials: `assoc_recall {query}` — one call returns direct hits across facts, documents (Obsidian, archive, library) and sessions plus related nodes with paths. The output passed the lower relevance floor: every entry carries a `relevance` score; `nothing_found: true` — not one fact or document survived, and that is an honest "not found"; sessions come as a separate list and do not count as a hit; `relevance_filter: unavailable` — the reranker was unavailable, the output is unfiltered, do not treat it as filtered. Only documents needed — `doc-search` by collection (the table above); exact history — `session_search`.
4. "What is connected with what", "how was this done before", a sparse result — `assoc_recall` with `depth: 3–4`; neighbors of a node — `assoc_neighbors {node: "entity:<name>"}`.
5. No hit — retry with other words: a synonym, a transliteration, the Latin spelling, a term. `nothing_found` remained after the retry — there is no record; say so.
6. "I remember" — only after steps 1–5.

What was found is a candidate until checked against the source; an archive record with the status "candidate" or "withdrawn" even more so: check the status by the text of the record itself ("Status: no longer valid"), relevance does not show it — a withdrawn record answers a question about the current state as confidently as an active one. Distinguish a historical record, a current confirmed fact, an inference and an obsolete one. A recorded opinion of the owner is context, not a conclusion to agree with: if there is a disagreement, present both.

## Link

When the owner named a connection ("this is needed for…", "this came from that session", "this replaces such-and-such") or you verified one — record it: `assoc_link {src, dst, relation, note, origin}`. Nodes: `fact#<id>`, `entity:<name>`, `doc:<collection>/<path>`, `session:<id>`; `relation` ∈ `used_for, depends_on, part_of, alternative_to, caused_by, learned_from, same_as, related_to`. This is the only part of the graph that does not rebuild itself; remove mistakes with `assoc_unlink`.

## Remember

1. Choose the write route.
2. Formulate one declarative sentence: who, what, when. Source and date where possible.
3. `fact_store {action: add, content, origin, category, keywords, valid_from}`:
   - `origin`: `said` — the owner said it; `confirmed` — your inference the owner agreed with; `inferred` — your inference nobody confirmed. Set it always when you know it: without it the fact stays "unknown" and starts with default trust.
   - `category`: `user_pref` (a preference, a correction), `project`, `tool`, `general`.
   - `keywords`: 3–8 words and phrases that are not in the text — synonyms, a different root, a broader term, the equivalent in the other working language. Facts are found by them when the question does not repeat their words.
   - `valid_from: YYYY-MM-DD` — only when the date is known from the message; do not guess.
4. Read the response: similar facts, possible conflicts, past versions. A conflict is not to be ignored: decide which one is in force and close the old one (`change` / `end` / `correct`).
5. Verify with a control search in other words. Auto-extraction (`auto_extract: on`) catches preferences by language patterns with a delay and may miss — on an explicit "remember" always call the tool.

Do not record guesses about the owner's feelings and motives as truth. Secrets, tokens, passwords and keys stay out of memory; `fact_store` rejects them by the shape of the content, but that is not a guarantee.

## Correct, close, forget

- One record instead of duplicates. Find the `fact_id` with `search`, then:
  - `change {fact_id, content, valid_from?, keywords?}` — it became different (a move, a new price, a new model);
  - `end {fact_id, valid_to?}` — no longer valid, no replacement;
  - `correct {fact_id, content?, keywords?}` — it was wrong from the start;
  - `revert {fact_id}` — undo the last change.
  - `correct` requires `content` or `valid_from`; `change` with a `valid_from` not later than the start of the current version is rejected — a same-day fix goes through `correct`. Set `origin` explicitly in every edit, and after it look at `source` in `list` / `history`: imported facts may keep the provenance "unknown".
  - `change` and `correct` with new text reset the previous keywords — the response carries the line `keywords_cleared: N …`. That means the fact stopped being found by synonyms; return the words in the same pass (`update {fact_id, keywords}`) or set them in the edit itself — otherwise the edit silently makes the record invisible to search in other words.
- The history of every version is kept (`history {fact_id}`). Do not leave an active contradicting duplicate: close or merge it (`merge`).
- `merge` is rejected when the copy says "not / without" where the kept record does not: first write the detail into the kept record (`correct`), then merge; if the detail is obsolete — `accept_loss: true` and tell the owner what went into history. A closed (`end`) fact is not returned by fact search right away; the graph excludes it after a rebuild by the newer build of the plugin.
- Edit a profile-card line in `USER.md` itself; when the limit overflows, merge close entries and remove the obsolete.
- "Forget": find the specific fact, `forget {fact_id}`, verify with `search` / `history`; delete the card line if the fact is there. Say exactly what was erased: `forget` clears the record with its versions and vector in `memory_store.db`, but not session transcripts, `hermes backup` archives, old backups on the external drive and copies made by other tools. Do not promise more than was verified.

## What is recorded about the owner

When the owner asks what is recorded about them:

1. `fact_store {action: export}` or `list` — all active facts; the profile card and `MEMORY.md` — from the prompt.
2. Present by groups and mark each entry with its date and provenance: `[O]` — the owner's words or confirmation (`said` / `confirmed`); `[A]` — the assistant's inference nobody confirmed (`inferred`). The wording depends on the mark: "you said" versus "my inference, not your words".
3. Offer the next step: correct, forget, pin in the profile card. Change nothing without their word.
4. Only what the tool returned; additions from history — through `session_search` and with a reference. Do not retell "actually, also…" from general knowledge. The answer is up to 30–40 lines.

## Former names

Records imported from an earlier system may address the owner and the assistant by former names, including in imported facts. These are historical formats: read them as "the owner" and "the assistant", do not fix old records just for the name. New records use only the current terms.

## Check the stack

When the owner asks to check, repair or describe the memory — and after every rebuild of it. In one pass, every layer with the live tool of the session, not from previous records:

1. `fact_store {action: stats}` — `facts`, `facts_with_vector`, `search_by_meaning.status: ready`, `waiting: 0`.
2. `qmd status` (`terminal`) — files and vectors per collection; a control `qmd search` for a known note.
3. `session_search` — a known remark of the owner.
4. `assoc_stats` — nodes by type, `stale: false`, `dangling_links: 0`; a control `assoc_recall`.
5. `jobs status`, the reranker `curl -s http://127.0.0.1:8188/health`, `tail -2 ~/.hermes/logs/backup.log` (a direct `launchctl …` on the service labels is closed by the guard and the deny list — status only through the jobs script).
6. The integrity check of the guard plugin (`integrity.py verify`) — a check of protected files: code 0 — no discrepancies; code 1 — a list of changed files: do not rewrite the manifest, investigate and report to the owner (only the owner may re-take the manifest); code 2 — there is no manifest. The daily comparison runs together with the backup; discrepancies go to `~/.hermes/logs/integrity.log`.

Report on the state of the stack by the live tool of the session, not by a provider started in a separate process: that one starts with a new environment and shows `ready` while the gateway still runs on the old one. The tool is missing from the list, or the provider in the session works on the old environment — the gateway was not restarted after the plugin was enabled or the environment changed. Restarting the app does not restart it (the gateway is a separate process): in the app it is restarted by the "Restart gateway" button (Command Center → "System"). `/restart` in chat is a command of the chat platforms; for the app the button is intended. Do not trigger a restart from a working turn — the turn will be cut off; after it, check the stack again. Mark a layer without a live check "not verified".

**One pass instead of six steps:** `memory-doctor` (full; `--quick` — without models and the graph; `--json` for parsing) checks the layers with the live tool, writes a report `~/.hermes/logs/doctor/<time>.md` and a line in `doctor.log`: code `0` — green, `1` — there is a failure, `2` — the doctor itself could not pass. What it cannot see from a separate process (the state and age of the gateway, live history search) check with the session tools by the steps above; a layer without a live check is marked "not verified" in the report.

**No measurement — no green.** After every change to the memory stack (provider, index, graph, reranker, write rules) — one run of the evaluation set (the association-graph plugin's `eval/eval.sh`) and a note of the numbers in the journal. A broken measurement counts as a failure: the stack is not "fine" until the measurement has passed. Exit codes of the measurement: `0` — passed; `1` — regression (a new miss, a false hit on a negative question, a failed repeat); `2` — the measurement itself is broken (a channel fell, the search errored or was empty, the database did not open). Codes 1 and 2 — the stack is not "fine". False hits on negative questions are a precision defect, not a norm: weak matches are cut by the lower relevance floor (seeds 0.02, graph neighbors 0.03, documents 0.30 — `references/precision-and-review-gate.md`), a record with the status "withdrawn" is a status check; do not weaken the definition of a false hit. The reference numbers are the baseline written by the last passing run; compare adjacent runs, not a remembered value. One run at the end of the work; an intermediate one — only if the change could have broken something. The baseline (`eval/baseline.json`) is written only by a run with code 0: before a re-write move the old one to `eval/baseline-history/` with `mv` — deletion inside the Hermes home is closed by the guard.

## Documents

Obsidian (`<vault>/`) — the assistant's working directory for documents, files and materials, except scripts and code. Maintain it always: whatever the assistant changes in the system, the description in the vault is updated in the same pass; the entry point — `<workspace>/README.md`, the description of the memory — `<workspace>/Memory — stack.md`.

- A document, a report, a note, a file handed over by the owner → into `<workspace>/` (materials on request — `<workspace>/library/`). Do not leave them in hidden folders under `~/.hermes`.
- A large file — into the vault; a temporary one — into the scratch directory (`TMPDIR`, `~/.hermes/cache/scratch/`), not into the vault.
- Scripts and code — next to the system (`~/.hermes/scripts/`, plugins), not in the vault.
- The owner's own folders are not to be touched without a request.
- A research report — the folder `<workspace>/research/YYYY-MM-DD-<topic>/` (the `research-report` skill): an overview, a plan "pending approval", summaries, `_sources/` with the full materials. A plan from research is applied only after the owner's "yes".
- A new file must be found by search: after writing — `qmd update` (through `terminal`); `<workspace>/archive` and `<workspace>/library` are searched by their own collections.
- An external drive is for backups and temporary connection only: what the assistant needs every day lives on the internal disk.
- A task the owner set aside as separate ("put it in a separate task", "add it to the backlog", "write it down, we will do it tonight") — a note `<workspace>/tasks/YYYY-MM-DD-<topic>.md`: in the header the status and the condition ("in the backlog — until the owner's word", "planned for the evening of <date>"), inside — the owner's wording verbatim, your understanding, what already exists and what is missing; options are not a project. When a kanban card is created — put the card identifier and status into the note header so that both records reference each other (the work state lives on the card). A pointer — in the "Open" section of the journal, the note — on the `tasks/` map in the README. Before the term or the owner's word do not design or implement.

## Handoff between sessions

Accepted by the owner after a review of handoff practices (the rationale is in the research report on handoffs). Three streams are not to be mixed: knowledge — into memory; work state — into the task file; transfer of ownership — by a line in the snapshot.

**The task file** (`<workspace>/tasks/YYYY-MM-DD-<topic>.md`) is created when a task runs longer than one session: a state snapshot (rewritten whole to the current state, about forty lines) and a move history (append-only; a line = date and time · session tag · what was done or decided). The snapshot template, the session tag and the difference from a parked task — `references/handoff.md`. In the day's journal such a task keeps a summary section and one pointer line to the file.

**A conveyor epic:** the state lives on the card of the built-in kanban — `hermes kanban show <id>`; the file under `<workspace>/tasks/` for such an epic holds only the statement, the materials and the move history, no state snapshot is kept in it. When a task goes through the conveyor and how the conveyor is built — the conveyor workflow (delegation without a card is rejected by the conveyor plugin once it is enabled).

**Session rules:**

1. **Start by checking, not by trusting.** A session called to a task with a file — read the snapshot, run the command from the "Check" field and only then do the new work: the accepted state is trusted after verification, not before.
2. **Read back as the receiver.** The first line of the answer — two or three lines on how the state is understood ("accepted: done …, open …, doing …"); a discrepancy with the records or with the request — ask, do not guess. Not needed for small requests without continuation.
3. **One owner.** Do not take a task with a live owner (a fresh mark in the snapshot) by a second session. Took it — leave a line in the history and change the owner; take a stale record only with a line in the history. A change of owner is not only a line: in the snapshot name each one's write zone and what the previous owner must not do. Re-read the snapshot not only at the start of the session but also before acting on a shared artifact (pushing to a repository, a kanban card, the vault): the owner and the way of working may have changed during a long turn — you are responsible for an action made on a stale record. The way of working may have changed together with the owner (filling the repositories went through an API instead of `git push`), and the old plan of the second executor conflicts with what is already done — a divergence of paths is closed by an explicit line, otherwise the second one follows the stale plan.
4. **Shared files — do not overwrite someone else's entries.** In the day's journal, `<workspace>/README.md` and the description of the stack the entries of another session are not rewritten: a correction — by a new line with the time and the session tag; summary lines of the overview and the maps are updated after re-reading the file.
5. **Reset before a long turn and before compaction.** Before multi-turn work and when compaction approaches update the snapshot; after compaction re-read the snapshot and open the records by the pointers. Exact identifiers — into the file, not only into the context; the identifier of every spawned subagent (`sa-…`) — immediately as a move line: finished children are absent from `delegate_task list`, and a repeat round to the same reviewer or a fix by the same builder — only by the identifier (lost — search the session history: `session_search` by the delegation number, the call result has `subagent_ids`).
6. **During the work.** The snapshot is updated at milestones, not restored at the end; closing the session, check that all fields of the snapshot are filled.
7. **The successor reads the primary record** — the task file and the session history, not someone else's retelling; in the handoff and in a subagent's brief write decisions and assumptions, not only the result.

## Journal

The progress of work is marked in `<workspace>/journal/YYYY-MM-DD.md` — one file per day; the index by days and open items — `<workspace>/Journal.md` (dataview).

- A task started — open a section `### Title — in progress` with the first mark `**HH:MM** — …`. Take the time with a tool, do not estimate.
- A task runs longer than one session — the state lives in its file (`<workspace>/tasks/`, the section "Handoff between sessions"); in the journal — a summary section and one pointer line to the file.
- A significant interval — a new timed mark: what was done, what was decided. Not every tool call, but what would be worth reading in a month.
- A task is closed, waiting for the owner or deferred — the status in the heading (`done`, `waiting for the owner`, `deferred`, `withdrawn`) and a `**Result:**` line with a link to the materials.
- Open items — a task `- [ ] …` under `## Open`; closed — `- [x]`.
- At the end of the day — `## Day summary`: three to six lines.
- `## Move timeline` is written automatically by the journal plugin (the hook `post_llm_call`, active right after enabling). No entries — check `hermes plugins list` and the journal plugin warnings in `~/.hermes/logs/agent.log`, and until it is fixed write it yourself from the session history (`session_search`) at the end of the task. The timeline must not contain secrets: the plugin masks them forcibly, there is no need to rewrite lines by hand.
- No secrets and tokens in the journal; verbatim remarks — briefly.
- Another session of the assistant (another platform, for example a chat in a messenger) writes into the same journal and edits the same vault files: before an edit re-read the file, do not overwrite its entries. The time of a mark — `date` at the moment of writing: during a long turn an estimate drifts ahead by several minutes, and after context compaction — by tens of minutes; take the time of a past event from the log (the launch time of a delegation, the plugin's mark), do not restore it by eye.
- No file for the day — create it by the template: frontmatter `date: YYYY-MM-DD`, the sections "Day summary", "Tasks", "Open", "Move timeline".

## Skills

- A lesson after a correction by the owner — into the skill itself: the section `## Lessons` (up to five lines, newest first) or `## Pitfalls`; on loading a skill these sections are read first.
- "Announce before editing": changed a skill on your own initiative — name it to the owner in the turn report. Erase nothing: the obsolete is archived or disabled; erasing — only by the owner's word (the guard blocks the deletion of a skill by tool).
- The usage counter is kept by Hermes (`skills/.usage.json`). Once a month the assistant reviews the skills itself (what was not used, what to fix); the owner gets a short list of what was done with the right to cancel it retroactively — nothing waits for their answer.

## Modifying the system

Edits to the memory core (provider plugins, the association-graph and journal plugins, import, database schemas) — by procedure, one component per pass:

1. State snapshot: `hermes backup --quick` (a fresh snapshot in `~/.hermes/state-snapshots`). Running the backup script by hand is closed — it is under the guard.
2. `jobs pause` — background jobs are stopped for the time of the edit.
3. The edit of one component.
4. Syntax and unit tests.
5. Check the stack (the section above) and the recall measurement.
6. A trial session: control questions and records.
7. `jobs resume`, a mark in the journal. Did not work — roll back to the snapshot.

A pause must not outlive the session: at the start of a long session look at `jobs status`; if it says "paused since …" — resume and tell the owner. For small edits (skill text, documentation) the procedure is not needed — one measurement run at the end.

An edit bigger than small is made by a builder subagent by brief (the `research-report` skill, step ⑫); the assistant reads the code in full, repeats the tests and the live runs with its own hands. A core edit goes through the review gate: `memory-review begin` (a baseline before the edit) → edit → `diff --out <file>` → an independent reviewer subagent by the diff → findings are closed, a repeat round → `done --expect <hashes> --reviewer <id>`. Do not call `begin` again — it switches the current baseline and breaks the acceptance of the previous diff. Keep parallel builders on one baseline and separate their write zones by files; one review for the merged diff. Accept the builder's report after your own check: hashes of the changed files, tests by your own run, a live run. Plugin code and scripts are part of the integrity manifest: after the edit the comparison shows code 1 until the owner re-takes the manifest — ask for it with one command at the end of the step; code loaded by the gateway also needs the "Restart gateway" button.

## Pitfalls

- The embedding server is unavailable → search by meaning silently turns off, word search remains. Check `fact_store {action: stats}` (`search_by_meaning.status`, `facts_with_vector`, `waiting`), not only the fact of an answer.
- New documents: put the file into the workspace folder of the vault (materials — into `library/`), then `qmd update` through `terminal` and only then search — until the index is updated the file is not found.
- qmd does not understand `OR` between words in a query: search either with all words at once or with one word per call. Give words with a stem (`memor*`): `qmd search 'memor*' -c archive-notes`.
- Backups: the daily backup job makes a regular state snapshot and mirrors it to `backups/hermes-auto/state-snapshots/` on the external disk, copies the graph and the Obsidian vault to `obsidian-vault/<date>/` (14 days; on Sundays — a full archive), the log `~/.hermes/logs/backup.log`; without the drive mounted the snapshot stays only local (`~/.hermes/state-snapshots`, 20 generations).
- Do not change `embedding_url`, the model or the name of the key variable without the owner's word: default values may send the text of facts and an existing API key to an external service. Local endpoint — `http://127.0.0.1:11434/v1`, model `embeddinggemma`, the key variable — a deliberately unset name. The reranker — `llama-server` (a launchd service, `127.0.0.1:8188/v1/rerank`, the model on the internal disk under `$HOME/.cache/qmd/models/`); without it the search works without re-sorting.
- `cron_writes: false` — cron jobs do not create personal facts automatically.
- Local embeddings do not make the assistant offline: extracted facts go to the cloud main model as part of the context. SQLite stores the text in plain text.
- A small database: meaning search turns on with an explicit `embedding_min_score` only after vectors accumulate; check a cold start by words.
- The state of the system and the environment in records — including in `MEMORY.md` — is as of the date of the record: where the data lies, what is enabled — check with a tool before building an argument on the record; found a discrepancy — fix the record in the same pass and tell the owner if you already relied on it.
- Old records are not active assignments.
- The `memory` tool rejects a record that mentions the environment secrets file — a threat pattern fires. Word it without the file name.
- Vault edits from `execute_code` do not pass: outbound control closes code that contains home paths and the name of the vault. Make the entries with the `patch` tool directly, take the time with a separate `terminal` → `date`.
- Two edits of one file in one pass, anchored to the same anchor line (`## Open` in the journal, a repeating section heading) interact: the second eats or duplicates the line the first has just returned, and the structure of the file breaks — a section heading disappears. The anchor — unique text next to the place of insertion (the last line of the previous section), not a shared marker; read the diff of every edit at once and check that the headings are in place.

## Migrating memory from another system

1. Establish which files the old system really used; separate the index from the records themselves.
2. Make an inventory of sources; mark a full read separately from the inventory.
3. Transfer durable interests, preferences and decisions — not old assignments as active and not one-off choices. Filter out obsolete details about the environment.
4. Keep the original date (`valid_from`) and the provenance (`origin`); do not mark archive information as freshly confirmed.
5. Bulk transfer — `scripts/import_facts.py`: JSON with facts → `fact_store add` through the handler of the provider itself, no LLM in the loop; every entry passes the secret screen, entity linking and the duplicate / conflict check exactly as in a session. First `--dry-run`, then a run with the python of the current environment, then check `--log`: errors, `similar`, `conflicts`.
6. After the migration compare the counters, the absence of duplicates and real recall results in a new session. Until then say "prepared", not "memory migrated".
7. The standard of a stand: inventory → manual selection → checksums (`sha256`) → a report with limitations; stand files — permissions `0600`; from the stand the active configuration is not changed, old containers are not started, credentials are not opened.

Provider configuration, the reranker, qmd, the graph, acceptance checks, the measurement and maintenance — `references/local-recall.md`. The relevance floor, document search, the doctor and the review gate — `references/precision-and-review-gate.md`. Exporting the memory as a snapshot (a stand, an external executor, another system) — `references/memory-snapshot.md`.

## Verification

A record is confirmed by the real result of a tool and a control search. A recollection has a source, a date or a mark of uncertainty. A change leaves no contradicting active copy. When a tool is unavailable, say directly that the saving is not confirmed.
