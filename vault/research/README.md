# research

One folder per research: `research/YYYY-MM-DD-<topic>/`. The folder is the result of the research, and the materials it was built from stay inside it, so that every claim can be traced to its source. Templates: `templates/research/`.

## Folder layout

| File | What it is | Template |
|---|---|---|
| `00-overview-<topic>.md` | the entry: status, where to start, the main point in five lines, the numbers, what was verified personally and what was not, related reports | `00-overview.md` |
| `plan-<topic>.md` | the plan pending approval — only when there is one; "nothing applied" until the owner says yes | `plan.md` |
| `01-...`, `02-...` | digests: one per subagent report or design, claims with their marks and references | `digest-NN.md` |
| `90-sources.md` | the sources ledger, built from every `sources.json` in the folder | `sources.md` |
| `99-verification.md` | what was verified by whom and how: against the primary source, by script, by the researchers themselves, by nobody; the independent cross-check | `verification.md` |
| `checklist-<topic>.md` | optional: the decision checklist for the owner to tick personally; the name is unique in the whole vault. Format — skill `decision-checklist` |
| `sources/<direction>/` | full materials: `findings.md` and `sources.json` per direction, `raw/` with verbatim copies, calculations and their listings next to the scripts | — |
| `sources/00-check/` | the assistant's own check: `findings.md` (table "what · address · confirmed by") and `sources.json` with the verbatim quotes used in the report | — |

Numbers fix the reading order: overview first, plan second, digests after, the ledger and the verification record at the end. `sources/` is a store, not a reading order: one folder per direction, the same file names inside each.

## Rules

- A subagent's report is a claim, not proof. The assistant re-verifies the key statements against the primary source — short commands with an exact fragment, not a whole page into the context. Re-running someone else's script shows reproducibility, not correctness: for the main calculation, write a short implementation of the key claim yourself. What did not hold is appended at the end of that researcher's `findings.md` as "Corrections after the check"; the note stays the researcher's statement.
- A plan from research is applied only after the owner's "yes". The plan header says "pending approval — nothing applied".
- Different hands: subagents research and write digests; the overview with its priorities and the plan are the assistant's own — that is a decision, not mechanics. No more than three subagents at once.
- Artifacts go into the vault at once: a `findings.md` or `sources.json` left in a working or temporary folder can vanish — copy it into `sources/<direction>/` as soon as the subagent returns, and check that it exists, has a size and holds no secrets. Scripts of a calculation, their results and raw data go into `sources/<direction>/calc/`; without them a repeat of the calculation is impossible.
- Every digest carries its marks: `[V]` verified by the assistant against the primary source, verbatim; `[C]` the researcher's claim with a reference, not checked; `[U]` unverified. Each key claim in the overview carries its source (`file:line` or URL).
- Final numbers of the ledger repeat in several files (the "Total" lines, the overview, the verification record, the `[S...]` references). After adding or requalifying a source, fix every place at once and recount the ledger by script against its own total. New sources go to the end of their group, so that existing numbers do not shift.
- Numbers from someone else's measurements were not reproduced — say so in `99-verification.md`.
- No secrets — not in `sources/`, not in the report. Saved copies of foreign pages are checked with a secret scanner; key-like examples inside them are listed, not removed silently.
- Paths in the report are conventions: one letter per root (`R/` — `sources/` of this folder, `H/` — the agent's home directory, `W/` — the working copy of a code base), defined once in the overview. Home paths and the owner's names do not go into the report.
- File names are ASCII. Names typed in a command can grow look-alike twins — check names, wiki links and words in the text with a script before assembling the report.
- Open questions get one pointer item each in `## Open` of the day file; a checklist gets one pointer item of its own. A checklist is executed only as ticked: the gate is "go", or the owner's answers to the marks — that is the "yes" for the ticked items.
