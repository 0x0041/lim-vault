# The vault

> Entry point for the assistant's working directory: the map, the keeping rules and what is never stored here. Read this first — everything else is reached from here. Update it in the same sitting whenever the system around the vault changes.

This folder is the assistant's working directory for documents, files and materials — everything except scripts and code, which live next to the system that runs them. Whatever the assistant changes, the description of it is updated here in the same sitting.

Folder names in this edition are English: `journal`, `tasks`, `research`, `library`, `archive`. In the owner's working vault they may be in the owner's language; the note types and the rules are the same — only the names change. Keep file and folder names in one alphabet: a name typed in a command can grow a look-alike twin, and the assistant then writes into one while the list shows the other.

## Map

| Folder or file | What lives there | How it is searched |
|---|---|---|
| `README.md` | this file: the map, the rules, where to start | the vault's full-text index |
| `journal/YYYY-MM-DD.md` | the day files: a summary per task with times and results, the open items, the turn log (written automatically by the plugin `lim-journal`) | the same index |
| `tasks/` | task notes, status in the header of each: a parked task (until the owner says so) and the journal of work in progress (state snapshot plus move history) | the same index |
| `research/YYYY-MM-DD-<topic>/` | research reports, one folder per date and topic: an entry overview, a plan pending approval (when there is one), digests, the sources ledger, the verification record, and `sources/` with the full materials | the same index |
| `library/` | documents and materials the owner handed over explicitly | its own index, separate from the main one |
| `archive/` | memory of a previous system, read-only: notes, summaries, session logs; verbatim exports are searched as files, not through an index | own indexes per kind; verbatim exports — file search |

Everything else in the vault belongs to the owner; the assistant writes there only on request.

### Outside the vault

| What | Where |
|---|---|
| Facts, session history, association graph | the assistant's memory stores under its home (`~/.hermes/memory_store.db`, `~/.hermes/state.db`, `~/.hermes/lim-graph/graph.db`); past sessions are read with `session_search` |
| Rules and persona | `~/.hermes/SOUL.md`, `~/.hermes/memories/USER.md`, `~/.hermes/memories/MEMORY.md` |
| Ways of working | `~/.hermes/skills/` — skills; the vault is kept by `personal-memory` |
| Scripts and code | `~/.hermes/scripts/`, `~/.hermes/plugins/` |
| The task board | the built-in Hermes kanban (`~/.hermes/kanban.db`): `hermes kanban list`, `hermes kanban show <id>`; rules — skill `task-conveyor` |
| Backups | outside the vault; the vault is included in the daily backup |

`~/.hermes` is the Hermes Agent home; with another agent, read these as "the agent's own home".

## Where to start a session

1. This file — the map and the rules.
2. Today's `journal/YYYY-MM-DD.md` — where things stopped.
3. The `## Open` section of the day file — what sessions are busy with, what waits for the owner.
4. Called in on a task that outlives one session — open its file in `tasks/`: read the state snapshot, run the command in the **Check** field, and restate in the first line of your reply, in two or three lines, how you understood the state; ask if it disagrees with the records or with the request. Do not take a task that has a live owner with a second session. Rules — skill `personal-memory`, section "Handoff between sessions". Backlog, parked items and questions to the owner live on the kanban: `hermes kanban list` (parked — in `scheduled`, questions — in `blocked`; `triage` stays empty — it is for new, unsorted items only); day files and notes keep only materials and history.
5. Details of past sessions — `session_search`.
6. Search: `assoc_recall` — facts, documents and sessions in one call; `qmd search "<words>" -c <collection>` — documents only. A new file is found after `qmd update`.

## What goes where

- Documents, files and materials — here, not in hidden folders. Large files go to the vault, temporary files to the temporary folder (`$TMPDIR`). Scripts and code live next to the system.
- A document, a report, a note, a file handed over by the owner — into the vault; materials on request — into `library/`. Nothing stays in the agent's hidden folders.
- A task started — a section in the day file; a significant stretch — a timed mark; closed — result and status.
- A task that outlives one session — its own file in `tasks/`: a state snapshot (rewritten down to the current state) and a move history (append-only). One task, one owner.
- Multi-step work — an epic on the kanban: the state on the card (`hermes kanban show <id>`); the file in `tasks/` holds only the statement, the materials and the move history. Rules — skill `task-conveyor`.
- Research: the result is a folder `research/YYYY-MM-DD-<topic>/`. Subagent reports are claims; the assistant re-verifies the key statements against the primary source. A plan from research is applied only after the owner's "yes".
- A decision about the fact base — into the memory system (`fact_store`), not into a note.
- A new file must be findable: after writing it — `qmd update` (through `terminal`); `library/` and `archive/` are searched by their own collections.

## Shared files

The day file, this overview and the stack description are shared between sessions. Never rewrite another session's lines; a correction is a new line with the time and the session label. Summary lines of this overview and of the map are updated after re-reading the file.

## Names

- Day file: `journal/YYYY-MM-DD.md`, one per day, frontmatter `date: YYYY-MM-DD`.
- Task file: `tasks/YYYY-MM-DD-<topic>.md` — the date the task was opened, then the topic in lowercase with hyphens.
- Research folder: `research/YYYY-MM-DD-<topic>/`. Files inside are numbered so that the sort order is the reading order: `00-overview-<topic>.md`, `plan-<topic>.md`, `01-...`, `02-...` (digests), `90-sources.md`, `99-verification.md`. Full materials — `sources/<direction>/`, one folder per direction, the same file names inside each (`findings.md`, `sources.json`); the assistant's own check — `sources/00-check/`.
- A checklist the owner marks personally: `checklist-<topic>.md`, a name unique in the whole vault.
- Links between notes — wiki links; after a rename, check names, links and words in the text with a script, not by eye.

## What is not stored in the vault

- Secrets, tokens, passwords, keys — never, in any note, including the turn log. The plugin masks them on write; by hand they do not go in at all.
- Platform data: account identifiers, access tokens, credentials of connected services — in the agent's secrets store, outside the vault.
- Personal automations: scheduled jobs, hostnames and domain names of the owner's machines, device names — next to the system that runs them, not in notes. A note says "the scheduled job", not its id or host.
- Verbatim words of the owner — briefly, and only when the exact wording matters (a decision, a correction); the turn log keeps one short flattened line per turn.
- Old records are not standing orders: a record with the status "candidate" or "retired" is history, not a current instruction.
