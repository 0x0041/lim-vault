---
tags: [research, verification]
date: YYYY-MM-DD
topic: topic
---

# Verification: topic

**Date:** YYYY-MM-DD. **How:** commands against the primary sources (the page fetched by command and the exact fragment searched for; `man` pages; license files; local code read), digest check scripts (quotes against the registry, links and names), a detector of home paths and personal terms, independent reviewers in a clean context — a first pass and repeated passes over the corrected places.

Path conventions — as in the overview: `R/` — `sources/` of this folder; `H/` — the agent's home directory; `W/` — the working copy of the code base under study.

## 1. Verified by the assistant against the primary source

| What | How many | Confirmed by |
|---|---|---|
| Claims of the researchers' notes | <n> checked: <n> confirmed verbatim, <n> not confirmed | `R/<direction>/findings.md`, sections <...>; <documentation, code, API> |
| Secrets in the materials | 0 matches by key patterns | a regex over every note, design and digest — counter 0 |
| Registries | every `sources.json` parses; the merged ledger — <n> entries | `<script>`; `90-sources.md` |

Total: <n> claims checked by commands — <n> confirmed verbatim, <n> not confirmed, <n> corrected.

An error of the assistant found by a reviewer, stated as such: <what was wrong, in which check, and why>.

## 2. Digest and draft check by script

| What | Result |
|---|---|
| Quotes in the digests, the plan and the overview | <n> verbatim; <n> replaced with the full line of the source |
| Links and names | broken links 0; mixed alphabets 0; <n> mixed words marked |
| Home paths and personal terms in the report files | 0 |

## 3. Verified by the researchers and designers themselves

| What | By whom | How |
|---|---|---|
| <claims> | researcher `<label>`, designer `<label>` | their own run; the listing in `R/<direction>/calc/` |

## 4. Verified by nobody

| Claim | Why | Where |
|---|---|---|
| <claim> | needs an action in an account, a live run, or the owner's word | digest `0N-...` |

## 5. Independent cross-check

| Pass | Scope | Claims | Confirmed | Refuted | Not checked |
|---|---|---|---|---|---|
| first | plan and overview | <n> | <n> | <n> | <n> |
| first | digests 01–03 | <n> | <n> | <n> | <n> |
| second | corrected places | <n> | <n> | <n> | <n> |

| Refuted | What was wrong | Fixed in |
|---|---|---|
| <claim> | <what the source actually says, with its address> | digest `0N-...`, plan |

Total over all passes: <n> claims — <n> confirmed, <n> refuted and corrected, <n> not checked. Registers: `R/00-check/xcheck-<scope>-{claims,verdict}-<pass>.*`.

## Result level

prepared | done | verified — and what exactly it means here: <one line>.
