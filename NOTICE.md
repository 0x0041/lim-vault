# Third-party notice

One file of this repository is a modified copy of a file from another project.

| File here | Original | Author | Copyright | Licence |
|---|---|---|---|---|
| `skills/obsidian/SKILL.md` | `skills/note-taking/obsidian/SKILL.md` in [Hermes Agent](https://github.com/NousResearch/hermes-agent) | Teknium (teknium1), Hermes Agent | Copyright (c) 2025 Nous Research | MIT, full text below |

## What was changed

Kept from the original: the structure, the rules for the vault path, reading, listing, searching, creating and appending notes, targeted edits and wikilinks.

Added or changed in this edition:

- without `OBSIDIAN_VAULT_PATH` the assistant asks for the path instead of assuming a default;
- a section on reading the vault on a phone or another device;
- in "Append to a note": a log written by a plugin is not appended by hand; time stamps come from `date`;
- in "Targeted edits": what to do when `patch` does not find text that is there; re-reading before a rewrite;
- in "Wikilinks": a link check after editing;
- a section on names with non-ASCII letters;
- the header: related skills and a mark that the file was modified; a line in the text that points here.

If you copy that skill out of this repository, take this notice with it.

Everything else in the repository is under the licence in `LICENSE`.

## Licence of the original

The licence file of Hermes Agent also carries a note on Google OAuth client credentials. It concerns the program, not this text, and is not repeated here.

```text
MIT License

Copyright (c) 2025 Nous Research

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
