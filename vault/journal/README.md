# journal

One file per day: `journal/YYYY-MM-DD.md`. The assistant's work log — a summary per task with times and results, the open items, and the turn log written automatically. Template: `templates/journal-day.md`.

## Note types in this folder

| Note | Shape | Written by |
|---|---|---|
| Day file | frontmatter `date`; title `# YYYY-MM-DD, Weekday`; sections `## Day summary`, `## Tasks`, `## Open`, `## Turn log` | the assistant (summary, tasks, open items); the plugin `lim-journal` (turn log) |
| Day index (optional) | this README with dataview queries over the day files | the assistant |

## Rules

- A task started — open a section `### <Task name> — in progress` under `## Tasks` with the first mark `**HH:MM** — ...`. Take the time from a tool (`date`), never estimate it.
- A task that outlives one session — the state lives in its file in `tasks/`; in the day file it keeps a summary section and one pointer line to that file.
- A significant stretch — a new timed mark: what was done, what was decided. Not every tool call — what would be worth reading a month later.
- A task closed, waiting for the owner or parked — the status in the heading (`done`, `waiting for the owner`, `parked`, `dropped`) and a `**Result:**` line with links to the materials.
- Open items — `- [ ] ...` under `## Open`; close with `- [x]`. One pointer item per open question; materials and history stay in the task and research files.
- At the end of the day — `## Day summary`: three to six lines.
- `## Turn log` is written by the plugin `lim-journal` (hook `post_llm_call`, one entry per turn). No entries — check `hermes plugins list` and the plugin's warnings in the agent log; until it is fixed, write the log yourself from the session history (`session_search`) at the end of the task. The log must not contain secrets: the plugin masks them on write, there is nothing to rewrite by hand.
- No secrets or tokens in the day file; the owner's words — briefly.
- Another session of the assistant (another platform) writes into the same day file and edits the same vault files: re-read the file before editing and never overwrite its lines. The time of a mark is `date` at the moment of writing — over a long move an estimate runs minutes ahead, after context compaction tens of minutes; take the time of a past event from the log, not by eye.
- No file for today — create it from the template: frontmatter `date: YYYY-MM-DD`, sections `## Day summary`, `## Tasks`, `## Open`, `## Turn log`.

## Day index

Two dataview queries in this README list the recent days and every open item across the day files. Paths are relative to the vault root; adjust them if the skeleton sits in a subfolder.

```dataview
TABLE WITHOUT ID
  file.link AS "Day",
  dateformat(file.day, "d MMMM yyyy, cccc") AS "Date",
  dateformat(file.mtime, "HH:mm") AS "Updated"
FROM "journal"
SORT file.name DESC
LIMIT 5
```

```dataview
TASK FROM "journal"
WHERE !completed
SORT file.name DESC
```

Empty `- [ ]` items in research folders are not picked up by the second query — it reads only `journal/`; keep one pointer item per checklist in the day file.

## Reading old records

An old day file is history, not a standing order. Older records may call the owner and the assistant by other names: read them as such, and do not correct old records just for a name.
