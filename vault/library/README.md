# library

Documents and materials the owner hands over explicitly: files, exported documents, reference material that the vault keeps because the owner said so. The assistant writes here only on request.

## Note types in this folder

- Handed-over materials: the file as received (PDF, Markdown, image, archive), name unchanged unless the owner asks otherwise.
- Notes made from a material on request — a summary, an extraction, a translation — named after the source with a suffix and linked to it.

## Rules

- The assistant does not put its own reports here: a research report lives in `research/`, a task in `tasks/`, a day in `journal/`.
- Files here are sources, not working notes: they are not edited. A correction is a new note next to the file.
- The folder is searched by its own index, separate from the main one: after adding a file, run `qmd update`; a search over the main collection does not return it.
- A file from the temporary folder or from a chat is copied here, not linked — the temporary folder is cleaned automatically.
- Large files belong here, in the vault, not in the agent's home. Secrets do not: a handed-over file that contains a key or a password is not stored, and the owner is told so.
