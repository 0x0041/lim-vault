# Handoff between sessions: the task file and the snapshot template

Accepted by the owner after a review of handoff practices. The rationale and the sources are in the research report on handoffs inside the vault.

## Three streams are not to be mixed

- knowledge (preferences, corrections, facts, procedures) — into memory;
- work state (goal, decisions, what is done, what is open, exact identifiers) — into the task file, not into memory;
- transfer of ownership ("another session is responsible for this now") — by an explicit line in the snapshot.

## The task file

Path: `<workspace>/tasks/YYYY-MM-DD-<topic>.md` (the Obsidian vault). It is created when a task runs longer than one session.

Two kinds of notes live under `tasks/`:

- **a parked task** — "put it in a separate task": the question and the context, the status "until the owner's word", do not design or implement;
- **a journal of ongoing work** — a state snapshot and a move history; about it below;
- **a conveyor epic** — the file holds the statement, the materials and the move history; no state snapshot is kept, the state lives on the card of the built-in Hermes kanban (the rules are in the conveyor workflow; delegation without a card is rejected by the conveyor plugin once it is enabled).

## Two parts of the journal

**The state snapshot** is rewritten whole to the current state and does not grow; the budget is about forty lines. The fields — from the important to the reference:

```
---
tags: [task]
date: YYYY-MM-DD
status: in progress | waiting for the owner | deferred | done
---
# <Title>

## State snapshot
- **Goal:**
- **Status:** where it stands; what and whom it waits for
- **Owner:** session <tag>, taken <time>
- **Check:** the command confirming the current state
- **Done:** milestones with time
- **Decisions and why:** including the rejected ones
- **Next:** one or two steps
- **If:** what to do on expected complications
- **Exact identifiers:** paths, commands, numbers, hashes — verbatim
- **Unverified and risks:**

## Move history
- YYYY-MM-DD HH:MM · <session tag> · <what was done or decided>
```

**The move history** — below the snapshot, append-only: a line = date and time · session tag · what was done or decided. The session tag — the first eight characters of `HERMES_SESSION_ID` without the prefix: `printenv HERMES_SESSION_ID | sed 's/^[^-]*-//' | cut -c1-8` (in the app the identifier starts with `local-` — `cut` over the whole string gives "local-1f" instead of the tag). Do not rewrite someone else's line; a correction — by a new line. Add a new line with an anchor on the end of the last line as a whole: an anchor on the middle of a long line glues two entries together and swallows the text to its end — after the edit look at the tail of the file (`tail`).

A snapshot without history is blind to causes; history without a snapshot makes one re-read what was already read — both are needed.

## What holds each rule

| Rule | Where from | What holds it | Boundary |
|---|---|---|---|
| An own file per task | a shared file is overwritten by parallel sessions; Devin keeps a repository with a rejected stale record | the rule; one owner per file | does not protect from two sessions that took the task without a mark |
| A snapshot with fixed fields | the OpenClaw checkpoint, the I-PASS mnemonic, the living document in SRE | the rule; completeness is checked by the assistant itself when closing the session | the effect in humans was measured for a set of measures, not for a single template |
| Shared — append-only | parallel sessions overwrite shared files (last-write-wins) | the rule and the protection of the tools from overwriting someone else's edit | a simultaneous edit of one line is possible — a rare case |
| Read-back by the receiver | "synthesis by receiver", read-back, three-way communication | the rule at the start of a session | proves attention, not the correctness of records |
| One owner | one owner of a document (SRE), do not change everything at once (aviation) | the rule | a "live" owner is determined by the time in the snapshot |
| A reset before a long turn and compaction | compaction is reversible while there are pointers (Manus, OpenClaw); a reset into memory before compaction (OpenClaw) | the rule and habit | the moment of compaction is felt approximately — rely on the length of the turn |
| Start by checking | the basic test at the start of a session (Anthropic); the Progress Ledger (Magentic-One) | the rule; the "Check" field in the snapshot | checks the current state, not the truth of records about the past |
| The state of a conveyor epic — on the board | the state in a database survives compaction and a restart; a file and the context do not (research on the task conveyor) | the built-in Hermes kanban; the conveyor plugin rejects delegation without a card (once it is enabled) | only for epics created on the board; tasks outside the conveyor are kept in a file as before |

What remained a rule without a separate item: the important on top; short; the "if" field; decisions and assumptions — in the handoff and in a subagent's brief; do not hand over in the middle of a critical operation; a minimum of retelling links.
