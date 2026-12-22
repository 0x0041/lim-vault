# lim-vault

A note-vault skeleton for an assistant that keeps its own working directory: the folder layout, the entry READMEs and the note templates that let an assistant on [Hermes Agent](https://github.com/NousResearch/hermes-agent) record what it did, what is open and what it decided — shipped without a single note. Copy `vault/` into an Obsidian vault (or any folder of Markdown files) and the assistant has a place to write; `templates/` gives every note type a fixed shape.

> **Status: early public preview.** The structure and the rules are ready to use, no notes are included. Try it on a copy of your vault first; reports of what does not fit are welcome.

## What is here

| Folder | What it holds |
|---|---|
| `vault/` | The skeleton: a README at the root and one in each of the five folders — `journal/`, `tasks/`, `research/`, `library/`, `archive/`. No notes; the assistant writes them. |
| `templates/` | Note templates with placeholder examples: a day file, a task file, and a research set — overview, plan, digest, sources ledger, verification record. |
| `skills/` | The skills that make the vault work: `personal-memory` — what goes where, how a day is journaled, how state is handed off between sessions, how recall is measured and kept honest (six references, six helper scripts); `obsidian` — work with notes in the vault, a modified copy of the skill shipped with Hermes Agent (see `NOTICE.md`). |
| `scripts/` | Command-line helpers for the Hermes kanban and the memory stack: `lim-kanban-fill.py` creates task cards from a TSV file (an example input is in `scripts/examples/`); `lim-kanban-triage-to-scheduled.py` and `lim-kanban-backlog-to-scheduled.py` move cards to `scheduled`; `lim-memory-doctor` and `lim-memory-review` run the check of the memory layers and the review gate for edits of the memory core. See `scripts/README.md`. |

## How to use it

1. Copy `vault/*` into the folder the assistant uses as its working directory. Keep the READMEs — `vault/README.md` is the entry point the assistant reads first in every session.
2. Make `templates/` the templates folder in Obsidian, or tell the assistant where it is; a new note is a copy of a template.
3. Install the skills from `skills/` into `$HERMES_HOME/skills/` (or the equivalent of your agent) so that the rules travel with the assistant, not with the vault. `obsidian` has the same name as the skill that comes with Hermes: put it in place of that one (`skills/note-taking/obsidian/`), or skip it if you want the stock version. The weekly reset (`weekly-review-planning`) and the review of work handed over on the board (`sdlc-review`) are stock Hermes skills: they are already installed with it and are not repeated here.
4. Point the plugin `lim-journal` (Lim Stack) at `journal/` if you want the turn log written automatically; without it the assistant writes the log by hand from the session history.
5. Rename the folders to your language if you like — the note types and the rules stay the same (`vault/README.md`).

## Principles

- **The vault is the working directory, not the memory.** Facts, session history and the association graph live in the assistant's memory system (Lim Stack); the vault holds documents — journals, task files, research reports, materials.
- **One note type, one shape.** A day file, a task file and a research folder always look the same, so the next session knows where to look before it reads.
- **Common files are append-only across sessions.** Day files and the entry README are shared; a correction is a new line with a time and a session label, never a rewrite of another session's text.
- **Nothing secret, nothing personal in the vault.** Secrets, tokens, platform data and private automations are kept elsewhere; the READMEs say where.

## License

MIT. See `LICENSE`.

`skills/obsidian/SKILL.md` is a modified copy of a skill from [Hermes Agent](https://github.com/NousResearch/hermes-agent), Copyright (c) 2025 Nous Research, MIT License. The original author is named in its header; the licence text and the list of changes are in [NOTICE.md](NOTICE.md).
