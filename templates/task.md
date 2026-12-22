---
tags: [task]
date: YYYY-MM-DD
status: in progress | waiting for the owner | parked | done
card: <kanban card id, only when a card was opened on the board>
---

# Task name

<!--
Three note types share the tasks/ folder; the `status` line tells them apart (rules: tasks/README.md).
- Parked task: the owner's wording, how it was understood, what exists, what is missing; no design,
  no implementation until the owner's word.
- Work journal (below): a state snapshot rewritten in full to the current state, about forty lines,
  plus an append-only history.
- Conveyor epic: the statement, the materials and the history only — no snapshot here; the state
  lives on the kanban card (`hermes kanban show <id>`).
-->

## State snapshot

- **Goal:** one sentence — what "done" means.
- **Status:** where it stands; what and whom it waits for.
- **Owner:** session <label>, taken YYYY-MM-DD HH:MM; write zone — which files this session edits, what the former owner must not do.
- **Check:** the command that confirms the current state (`<command>` → `<expected output>`).
- **Done:** milestones with time.
- **Decisions and why:** including the rejected ones.
- **Next:** one or two steps.
- **If:** what to do on the expected complications.
- **Exact identifiers:** paths, commands, numbers, hashes, subagent ids — verbatim.
- **Unverified and risks:** what was taken on trust, and from whom.

## History of moves

- YYYY-MM-DD HH:MM · <session label> · <what was done or decided>
