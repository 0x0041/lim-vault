# archive

Read-only memory of a previous system: what the assistant was before the current stack was assembled. Kept so that old knowledge stays reachable. Nothing here is a standing order.

## What is stored

| Subfolder | What | How it is searched |
|---|---|---|
| `notes/` | the notes of the previous system | its own index |
| `summaries/` | summaries written by the previous system | its own index |
| `sessions/` | session logs of the previous system | its own index |
| `raw/` | verbatim exports of sessions, one JSON record per line | file search only; not in any index |
| `library/` | the previous system's library | its own index |
| `state/`, `removed/` | exported state and what was removed on import | file search |

Each kind has its own index (`archive-notes`, `archive-summaries`, `archive-sessions`); the main index of the vault does not cover this folder. The verbatim layer is searched as files (`search_files`), never through an index.

## Rules

- Nothing is edited or deleted here. The archive is imported once; later corrections are made in the fact base (`fact_store`), not in the archived note.
- Statuses "candidate" and "retired" in a record mean unconfirmed or outdated. Relevance scores do not show the status — a retired record answers a question about the current state as confidently as an active one. Check the status in the text of the record itself ("Status: no longer valid").
- Older records may call the owner and the assistant by other names; read them as "the owner" and "the assistant", and do not correct old records just for a name.
- A record found in the archive is a candidate until checked against the source. Distinguish a historical record, a current confirmation, a conclusion and an outdated one.
- Migration from the archive into the fact base: durable interests, preferences and decisions — not old instructions as active ones, not one-off choices. The original date and origin are kept; archived data is not marked as newly confirmed.
