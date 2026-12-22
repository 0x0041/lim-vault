---
name: obsidian
description: Read, search, create, and edit notes in the Obsidian vault.
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Obsidian, Notes, Markdown, Vault]
    related_skills: [personal-memory, research-report]
    modified_by: lim-vault contributors
---

# Obsidian vault

> Modified edition of the `obsidian` skill shipped with Hermes Agent. Copyright (c) 2025 Nous Research, MIT License. The licence text and the list of changes are in `NOTICE.md` at the root of the `lim-vault` repository; keep that notice with copies of this file.

Use this skill for filesystem-first Obsidian vault work: reading notes, listing notes, searching note files, creating notes, appending content, and adding wikilinks. Throughout this skill **the owner** is the person the assistant works for.

## Vault path

Use a known or resolved vault path before calling file tools.

The documented vault-path convention is the `OBSIDIAN_VAULT_PATH` environment variable, for example from `${HERMES_HOME:-~/.hermes}/.env`. If it is unset, ask the owner for the vault path (a common location is the Documents folder).

File tools do not expand shell variables. Do not pass paths containing `$OBSIDIAN_VAULT_PATH` to `read_file`, `write_file`, `patch`, or `search_files`; resolve the vault path first and pass a concrete absolute path. Vault paths may contain spaces, which is another reason to prefer file tools over shell commands.

If the vault path is unknown, `terminal` is acceptable for resolving `OBSIDIAN_VAULT_PATH` or checking whether the fallback path exists. Once the path is known, switch back to file tools.

## Reading the vault on a phone or another device

Do not assume the vault is on the phone. A vault under the user's Documents folder reaches iCloud Drive only when macOS Desktop & Documents sync is on — check, do not guess:

```bash
ls "$HOME/Library/Mobile Documents/com~apple~CloudDocs/Documents"   # vault visible there = iPhone can read it
```

If it is not there, the options are moving the vault into iCloud Drive, Obsidian Sync (paid) or git; a plain markdown viewer app for single shared `.md` files needs no sync at all. Moving or re-syncing the vault changes where every future write lands — only on the owner's explicit OK.

## Read a note

Use `read_file` with the resolved absolute path to the note. Prefer this over `cat` because it provides line numbers and pagination.

## List notes

Use `search_files` with `target: "files"` and the resolved vault path. Prefer this over `find` or `ls`.

- To list all markdown notes, use `pattern: "*.md"` under the vault path.
- To list a subfolder, search under that subfolder's absolute path.

## Search

Use `search_files` for both filename and content searches. Prefer this over `grep`, `find`, or `ls`.

- For filenames, use `search_files` with `target: "files"` and a filename `pattern`.
- For note contents, use `search_files` with `target: "content"`, the content regex as `pattern`, and `file_glob: "*.md"` when you want to restrict matches to markdown notes.

## Create a note

Use `write_file` with the resolved absolute path and the full markdown content. Prefer this over shell heredocs or `echo` because it avoids shell quoting issues and returns structured results.

## Append to a note

Prefer a native file-tool workflow when it is not awkward:

- Read the target note with `read_file`.
- Use `patch` for an anchored append when there is stable context, such as adding a section after an existing heading or appending before a known trailing block.
- Use `write_file` when rewriting the whole note is clearer than constructing a fragile patch.

For an anchored append with `patch`, replace the anchor with the anchor plus the new content.

For a simple append with no stable context, `terminal` is acceptable if it is the clearest safe option.

**A log that a plugin writes is not yours to append.** If the `lim-journal` plugin is on, the section `## Turn log` of `journal/<date>.md` gets an entry after every turn, and the plugin holds `<date>.md.lock` while writing. Read the end of the file first: your reply lands there by itself, and a manual entry duplicates it and can race the lock. Edit by hand only what the plugin does not write: the day summary, the tasks with their `**Result:**` lines, the open items, a correction.

Stamp entries with the time from `date`, not with the start of the session. A long session can cross midnight, and then the entry belongs in today's file. Correct a wrong stamp with a visible mark (new time and session tag) instead of rewriting it silently, so that other sessions see the change.

## Targeted edits

Use `patch` for focused note changes when the current content gives you stable context. Prefer this over shell text rewriting.

When `patch` answers `Could not find a match` for text you know is in the note, do not retry variations of the anchor — a large note heavy with multibyte text (a day diary or the vault README past ~100 KB, especially in a non-Latin script) makes the matcher unreliable. First confirm the text really is there (`grep -c`; set `LC_ALL=en_US.UTF-8`, and avoid `grep -o` with counted wildcards like `.\{60\}…` — on multibyte text it silently prints nothing while the plain phrase matches). Then write the edit as a small Python script that holds each anchor as a constant, prints how many times every anchor matched, refuses to write unless each is exactly 1, and applies only with an explicit `--apply` flag; run it through `scripts/run_utf8.py` of the `research-report` skill (repository `lim-skills`) so non-ASCII literals cannot trip the encoding check. Keep the script in the scratch dir — it is a tool of the moment, not a vault artifact.

Re-read the note in full before a rolling rewrite: another session may have edited it since your last read, and a stale mental copy is the usual reason a hand-typed anchor misses.

## Wikilinks

Obsidian links notes with `[[Note Name]]` syntax. When creating notes, use these to link related content.

Before delivering a report or after editing links, run `scripts/linkcheck.py <vault workspace root> <report folder>` of the `research-report` skill, if it is installed: broken wikilinks and names with mixed alphabets must both be 0.

## Names with non-ASCII letters

A folder or file name in a non-Latin script, typed again by hand in a command, can pick up Latin look-alike letters (a word meant in one script comes out in another while the glyphs look identical): a twin folder appears beside the real one and the write lands in the wrong place. Create a folder once, then locate it by an ASCII mask (`find … -maxdepth 2 -type d -name '05-*'`, glob `'*5-*/B-*/'`) instead of retyping the name; "file not found" for a path that certainly exists is a reason to look at the name's bytes (`xxd -p`). Give subagents folders with ASCII-only names.
