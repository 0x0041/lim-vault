# lim-vault scripts

Maintenance scripts for the task board and the memory of a
[Hermes Agent](https://github.com/NousResearch/hermes-agent) assistant: three scripts that fill the `hermes kanban`
board from a file and re-park the backlog, and two wrappers that run the memory doctor and the review gate for edits
of the memory core. Python 3.9+, standard library only; the external program is the `hermes` CLI. The two wrappers
need the lim-graph plugin (see «Dependencies»).

The helpers of the memory skill (facts import, question sets, floors, chunking, load) are not here: they live with the
skill in `../skills/personal-memory/scripts/`, and its `SKILL.md` says when to run each.

The scripts do not import one another: each carries its own board helper, so any of them can be taken alone.

```
lim-kanban-fill.py [--dry-run] [--board SLUG] [--out FILE] CARDS.tsv
lim-kanban-triage-to-scheduled.py [--dry-run] [--board SLUG] [--epic-prefix PREFIX] [--skip-title TITLE] [--reason TEXT] [--out FILE]
lim-kanban-backlog-to-scheduled.py [--dry-run] [--board SLUG] [--epic-prefix PREFIX] [--reason TEXT]
lim-memory-doctor [--quick] [--layers db,vectors,...] [--home DIR] [--json]
lim-memory-review begin | diff [--out FILE] | done --expect <sha256>,... --reviewer <id> | adopt ... | status [--json]
```

## Scripts

| Script | Purpose | Reads | Writes |
|---|---|---|---|
| `lim-kanban-fill.py` | Creates cards from a TSV file; a re-run creates nothing twice | `CARDS.tsv`; `hermes kanban list --json` | the board: `create`, `schedule`, `comment`; a TSV report |
| `lim-kanban-triage-to-scheduled.py` | Moves the backlog out of `triage` by recreating every card as `scheduled` and archiving the old one | `hermes kanban list --status triage --json` | the board: `create`, `schedule`, `archive`; an old-to-new id map |
| `lim-kanban-backlog-to-scheduled.py` | The same move in place: `schedule` on every card in `triage` | `hermes kanban list --status triage --json` | the board: `schedule` |
| `lim-memory-doctor` | Runs the memory doctor: layer checks, a report, an exit code | the memory stores, read-only | `~/.hermes/logs/doctor/<time>.md`, `~/.hermes/logs/doctor.log`; in full mode a stale association graph is rebuilt |
| `lim-memory-review` | Runs the review gate for edits of the memory core | the files of the memory core | `~/.hermes/lim-graph/reviewed.json`, `~/.hermes/lim-graph/baseline/<time>/` |

The report of the fill and the id map of the recreating script are written next to the script by default
(`result.tsv`, `lim-kanban-triage-to-scheduled-<YYYYMMDD>.tsv`); `--out` names another file.

## Order of running

1. **Fill.** `lim-kanban-fill.py --dry-run cards.tsv` shows what would be created and what is already on the
   board; `lim-kanban-fill.py cards.tsv` creates it and writes the report. Cards with the placement `deferred`
   land in `scheduled` at once and never pass through `triage`.
2. **Backlog that already sits in `triage`** (parked by hand or by `hermes kanban create --triage`) is moved by
   `lim-kanban-backlog-to-scheduled.py`, in place. If the board refuses the transition and the cards stay in
   `triage`, `lim-kanban-triage-to-scheduled.py` recreates them. Both take `--dry-run`: run it first.
3. **Doctor.** `lim-memory-doctor --quick` on a schedule (the schedule is the owner's to set) and after every change
   to the memory stack; the full run adds the graph layer and the eval freshness check. The exit code is the signal:
   a scheduler that runs the doctor notifies on failure only.
4. **Review.** Around every edit of the memory core: `lim-memory-review begin` → edit → `lim-memory-review diff
   --out FILE` → a reviewer who did not author the edit → `lim-memory-review done --expect <sha256>,... --reviewer
   <id>`. `lim-memory-review status` lists what is still unreviewed.

## lim-kanban-fill.py

The input is a tab-separated file with one header line; blank lines and `#` lines are ignored, columns may follow in
any order. Required columns: `key`, `title`, `placement`, `priority`, `parent`, `body`, `comment`. Inside a cell
`\n` is a newline, `\t` a tab, `\\` a backslash. A full file with conditional cards is in
`examples/kanban-fill.example.tsv`.

- `key` — the identity of the card. It is the first body line, `Key. <key>`, and the `--idempotency-key` of
  `hermes kanban create`; both protect from duplicates: the key line finds a card made by an earlier run or by
  hand, the CLI key is the board's own dedup. Keep the key stable while editing the file: a changed key is a new card.
- `placement` — `task` (default; `todo`, under its parent when the row has one), `epic` (a container: created
  `blocked`, with a comment «do not dispatch; the work is done by the child cards»), `blocked` (waits for the
  owner's answer: created `blocked`, with a comment), `deferred` (parked backlog: created `blocked`, then
  `schedule`-d, which gives `scheduled` without a deadline — a card the dispatcher never takes; un-park it with
  `hermes kanban promote <id>`).
- `priority` — an integer or empty (then the board default applies).
- `parent` — the key of another card: already on the board, or given by an **earlier** row. A parent that comes
  later or never stops the run before anything is created.
- `body` — free text after the key line; the example uses `**Section.** text` paragraphs.
- `comment` — a free note added once, to a card created by this run (cards already on the board are not touched).

A card whose key is on the board is reported as `existing` with its current status, whatever the row says — the
script never edits or re-parks a card it already knows. The report lists `status`, `id`, `title` and
`created` / `existing`, created cards first.

## lim-kanban-triage-to-scheduled.py and lim-kanban-backlog-to-scheduled.py

Both move what sits in `triage` to `scheduled` without a deadline, with the same reason note (`--reason`), and
both take only cards still in `triage`, so a re-run is harmless.

- `lim-kanban-backlog-to-scheduled.py` is the light one: one `schedule` call per group — cards, then epics.
  Nothing is recreated, ids stay. The call is `schedule <first id> <reason> --ids <other ids>`: the positional pair
  goes first because the argument parser hands a leading `--ids` list the positionals too, and the call fails.
- `lim-kanban-triage-to-scheduled.py` recreates every card (`create --initial-status blocked` → `schedule`) with
  its title, body and priority, then archives the old one. Epics (`--epic-prefix`, a title prefix) go first so
  their new ids replace the old ones in the other bodies. The old-to-new map is written to the report file: notes
  and messages that cite old card ids need it, because the old id lives on only in the archive. `--skip-title`
  (repeatable) leaves named cards alone.

## lim-memory-doctor

A wrapper: it finds an interpreter and the lim-graph plugin and `exec`s the plugin's `limgraph/doctor.py` with
every argument passed through. Layers: `db`, `vectors`, `services`, `search`, `graph`, `recall`, `provenance`,
`review`, `integrity`, `backup`, `negatives`, `board` (`--layers a,b` picks a subset). `--quick` skips the layers
that raise the graph. `--home DIR` points at another home (tests on a temporary copy). `--json` gives the result
as JSON instead of the report. The doctor reads the stores read-only; the one write besides its own report and
journal is the rebuild of a stale association graph in full mode.

## lim-memory-review

A wrapper of the same shape for `limgraph/review.py`. An edit of the memory core is accepted only when a reviewer
who did not author it saw exactly this text: `done --expect` compares the hashes with the disk at the moment of
acceptance and refuses anything that changed after the diff was taken. `adopt --note` loads a state without a
review and works only while the registry is empty (bootstrap). The list of files that make up the memory core is
in `review.py`.

## Dependencies

- **`hermes` CLI** with its `kanban` subcommands `list`, `create`, `schedule`, `comment`, `archive`, `stats`; by
  hand: `promote` (un-park), `show`. Needed by the three Python scripts.
- **The lim-graph plugin** (`limgraph/doctor.py`, `limgraph/review.py`) — needed by the two wrappers; without it
  they exit with code 2. Where they look: `LIM_GRAPH_HOME`, then `../plugins/lim-graph` next to the script (the
  usual layout: `scripts/` beside `plugins/`), then `~/.hermes/plugins/lim-graph`.
- **Python**: the wrappers run the plugin with `LIM_PY`, else `python3` on `PATH`.
- The doctor's and the gate's own dependencies (the search CLI, the integrity verifier, the eval, the provider,
  the backup log) are the plugin's; a layer that cannot be checked is reported as «not checked», never as «ok».

## Precautions

- **The three kanban scripts change the board.** Every one of them has `--dry-run`: it reads the board and prints
  the plan, nothing else. Run it first, and point `--board SLUG` at a test board before the real one.
- **The fill is idempotent by key, nothing else.** A changed key means a new card; a changed title or body of an
  existing card is not pushed to the board.
- **The recreating script archives cards.** Old ids stop being live; anything outside the board that cites them
  needs the id map. The in-place variant keeps the ids — prefer it when the board accepts it.
- **`scheduled` without a deadline is parked, not done.** Such cards are invisible to the dispatcher until
  `hermes kanban promote <id>` lifts the hold.
- **The doctor writes a report and a journal line on every run** and rebuilds the graph in full mode; it never
  touches facts or transcripts, and the report carries record names only.
- **The review gate refuses by design**: a hash that does not match the disk now is a refused edit, not an error
  to work around. `adopt --note` is for the empty registry only.

## Exit codes

| Script | 0 | 1 | 2 |
|---|---|---|---|
| `lim-kanban-fill.py` | done, also when every card already existed | a malformed row, a parent without an earlier row, a failed `hermes kanban` call | — |
| `lim-kanban-triage-to-scheduled.py`, `lim-kanban-backlog-to-scheduled.py` | done | a failed `hermes kanban` call | — |
| `lim-memory-doctor` | green, warnings allowed | there is a FAIL | the doctor could not run: no interpreter, no plugin, no environment |
| `lim-memory-review` | done | refused, or unreviewed edits for `status` | the tool cannot work: no interpreter, no plugin |
