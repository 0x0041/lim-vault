# tasks

One file per task kept apart from the day file: `tasks/YYYY-MM-DD-<topic>.md`. Template: `templates/task.md`.

## Note types in this folder

The type is stated by the `status` line in the header of each note.

| Type | When it is opened | What it holds |
|---|---|---|
| Parked task | the owner asks to put a task aside — into a separate task, into the backlog, for a set time | the owner's wording, how it was understood, what already exists and what is missing; status "parked — until the owner says so" or "scheduled for <date>". Options, not a design |
| Work journal | a task is led for more than one session | a state snapshot (rewritten in full to the current state) and a move history (append-only). Rules — skill `personal-memory`, section "Handoff between sessions" |
| Conveyor epic | a multi-step task opened on the kanban | the statement, the materials and the move history only; no state snapshot here — the state lives on the card (`hermes kanban show <id>`). Rules — skill `task-conveyor` |

## Rules

- A parked task is not designed and not implemented before its time or the owner's word.
- When a card is opened on the board, its identifier and status go into the note header so that both records refer to each other: the state of the work lives on the card. One pointer item in `## Open` of the day file, one line in the map of the vault README.
- Work journal: the snapshot is rewritten on milestones, not restored at the end; closing a session, check that every field of the snapshot is filled. Before a long move and when compaction approaches, update the snapshot; after compaction, re-read it.
- One task — one owner. A task with a live owner (a fresh mark in the snapshot) is not taken by a second session. Taking it over is a line in the history and a new owner in the snapshot, naming the write zone of each and what the former owner must not do.
- History is append-only: one line = date and time · session label · what was done or decided. Never rewrite another session's line; a correction is a new line. Append with the anchor on the end of the last line as a whole, then read the tail of the file — an anchor in the middle of a long line glues two entries together.
- The session label is the first characters of the session id (`HERMES_SESSION_ID` without its prefix); it lets a line be traced back to the session through `session_search`.
- Exact identifiers — paths, commands, numbers, hashes, ids of launched subagents — go into the file, not only into the context.
- A successor reads the primary record — the task file and the session history — not someone else's retelling; write decisions and assumptions into the handoff, not only the result.
- Three streams are not mixed: knowledge goes into memory, work state into the task file, a change of owner into a line in the snapshot.
- There is no shared handoff file: parallel sessions would overwrite it.
- A closed task keeps its file — status `done` (or `dropped`) in the header and a short result with links to the materials. The folder is not pruned automatically.
