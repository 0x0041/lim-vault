# Handoff between sessions: the task file and its template

## Three streams stay apart

- knowledge (preferences, corrections, facts, procedures) goes into memory;
- the state of work (goal, decisions, what is done and open, exact identifiers) goes into the task file;
- a change of owner is an explicit line in the snapshot.

## The task file

`<workspace>/tasks/YYYY-MM-DD-<topic>.md`, opened when a task outlives one session. Three kinds of notes share the folder:

- **parked task:** the owner's wording and the context; no design and no work before the owner's word;
- **work journal:** a state snapshot and a history, described below;
- **epic on the board:** statement, materials and history only. The state lives on the kanban card, because a database survives compaction and restarts. Rules: skill `task-conveyor` in `lim-conveyor`.

The snapshot is rewritten in full to the current state and does not grow; about forty lines. The important fields come first:

```
---
tags: [task]
date: YYYY-MM-DD
status: in progress | waiting for the owner | parked | done
---
# <Title>

## State snapshot
- **Goal:** what "done" means
- **Status:** where it stands; what and whom it waits for
- **Owner:** session <tag>, taken <time>; write zone; what the former owner must not touch
- **Check:** the command that confirms the current state, and its expected output
- **Done:** milestones with time
- **Decisions and why:** including the rejected ones
- **Next:** one or two steps
- **If:** what to do on expected complications
- **Exact identifiers:** paths, commands, numbers, hashes, subagent ids, verbatim
- **Unverified and risks:**

## History of moves
- YYYY-MM-DD HH:MM · <session tag> · <what was done or decided>
```

The history is append-only: another session's line is never rewritten, a correction is a new line. Append with an anchor on the whole last line; an anchor in the middle of a long line glues two entries together. Look at the end of the file afterwards.

The session tag is the first eight characters of the session id without its prefix, so that a line can be traced through `session_search`:

```sh
printenv HERMES_SESSION_ID | sed 's/^[^-]*-//' | cut -c1-8
```

A snapshot without history does not show reasons. History without a snapshot makes the next session read everything again. Keep both.

## Why each rule exists, and where it ends

| Rule | Reason | What it does not cover |
|---|---|---|
| One file per task | parallel sessions overwrite a shared file, the last write wins | two sessions that took the task without a mark |
| Fixed fields in the snapshot | a gap is visible; structured handoffs in medicine and incident response work the same way | the truth of what is written in the fields |
| Shared files are append-only | nobody's entry disappears | two edits of one line at the same moment |
| Read-back by the receiver | a misunderstanding shows before work starts | it proves attention, not that the records are right |
| One owner | two writers undo each other | "live" is judged by the time in the snapshot, so also look at modification times |
| Save before a long move and before compaction | after compaction only pointers and files remain | the moment of compaction is a guess; go by the length of the turn |
| Start with the check | the state may have changed since the note | it checks the present, not the notes about the past |

Also: keep it short, put decisions and assumptions into a subagent's brief as well, do not hand over in the middle of a critical operation, and keep the chain of retelling short.
