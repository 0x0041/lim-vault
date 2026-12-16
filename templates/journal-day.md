---
date: YYYY-MM-DD
tags:
  - journal
---

# YYYY-MM-DD, Weekday

<!--
One file per day. The assistant writes Day summary, Tasks and Open; the plugin lim-journal appends
to Turn log after every turn. Status words in a task heading: in progress | waiting for the owner |
parked | done | dropped. Take times with the `date` tool, never estimate them.
-->

## Day summary

_(filled in at the end of the day: three to six lines)_

## Tasks

### Task name — in progress

**HH:MM** — what was asked and how it was understood; what exists already, what is missing.
**Open:** what is being checked, what the next line waits for.
**HH:MM** — a significant stretch: what was done, what was decided.

### Task name — done, HH:MM

**HH:MM** — the first mark: how the task was understood and what existed at the start.
**HH:MM** — what was decided, with the reason.
**Result:** what came out, with links to the materials (`tasks/YYYY-MM-DD-task-name.md`,
`research/YYYY-MM-DD-topic/00-overview-topic.md`).

### Task with a file in tasks/ — summary and one pointer

**HH:MM** — opened; the state and the history live in `tasks/YYYY-MM-DD-task-name.md`.

## Open

- [ ] Open item — where the state lives, what it waits for; one pointer per item.
- [x] Closed item — closed HH:MM, the result in one line.

## Turn log

<!--
Written by the plugin `lim-journal`, never by hand. One entry per turn, appended at the end of
this section. Format:
- **HH:MM** `a1b2c3` — user: "<request>"
  assistant: <reply> · tools: read_file, terminal
- **HH:MM** `a1b2c3` — background task results arrived
  assistant: <reply> · tools: —
-->
