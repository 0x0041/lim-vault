# A public labelled set on an isolated stand

Your own set measures the stack on your own wording. A public one gives an outside reference. It is a separate piece of work, not a change of the live memory.

## Choosing a set

**Material first.** A set says something about recall only if its material is of the kind you store: facts about a person, notes, journals, questions such as "what did I decide" and "when". Dialogues between other people test the mechanics (pointers, negatives, counting, filtering). Call such a result "a check of the mechanics", not "our quality".

It also needs a **pointer to the evidence** for each question and **negatives**. Without the first you cannot count hits, without the second you cannot count false ones.

| Set | What it is | Use |
|---|---|---|
| LoCoMo | long dialogues between two people; questions with evidence pointers, including unanswerable ones | mechanics and near-answers. Its licence is non-commercial: check it before you publish anything derived |
| LongMemEval | a person talking to an assistant: preferences, updates, dates, questions to abstain from | closer to assistant memory, although the material is raw dialogue and not notes |
| Your own closed set | questions from another part of your memory, not used for tuning | the only one whose material is exactly yours |

Check pointers before relying on them. In some sets a part does not resolve, and some give no pointers per question at all.

Unanswerable questions may point at a near-answer, where the topic is present and the detail is not. Do not count that pointer as a hit. For such a question any returned record is a false one.

## What may be compared

- Published scores are often **answers graded by a model**. A share of evidence found in the top five is another metric. Put them side by side only with that remark.
- Compare in **one unit.** Finding one dialogue turn among hundreds is much harder than finding one session among twenty. A table that mixes them can turn a win into a loss.
- The honest gain is measured against **your own word-search baseline on the same data**, with the same route and without vectors or reranker.
- The original language and a translation give two different results. Run the original first, because it is comparable with others. A translation changes only the text fields; ids, names and dates stay.

## The stand

The live databases, index, graph and baseline are not touched. Prove it with hashes and modification times taken **before the first step** and after the last.

- Give it its own home: `HERMES_HOME=<stand>/home` for facts, graph, sessions and settings, `QMD_CONFIG_DIR=<stand>/config/qmd`, `XDG_CACHE_HOME=<stand>/cache` for the index. Check that your version of qmd honours these variables: `qmd status` must show the stand's collections and not yours.
- Keep the corpus **outside the vault**, otherwise the live index picks it up.
- The harness imports the plugin by path. Run a copy with `PYTHONPATH` pointing at the plugin, and declare in the stand's `index.yml` every collection the plugin expects.
- Turns become facts with the speaker, the date as `valid_from` and the speaker as an entity. Sessions become one document each, with the turn id in the text. Save the map from turn id to fact id: expectations are made from it. Compute the vectors, or the meaning channel is silently absent.
- Stop words, stemming, routes and floors belong to a language. The stand gets its own through its configuration, and its own calibration on its own negatives. Do not carry over the live floors, and do not change the core for one set.

## The report

- Show two modes, with the floor and without. On near-answers a floor with zero false hits also silences real answers. In published protocols the model that answers decides to abstain, not the search.
- Give strict and loose numbers (hit@1, 5, 10; all evidence in the top five), split by question category, plus false hits, the baseline, time, number of paid calls and the configuration.
- Say when a negative returned something the rule does not count, such as an entity card. "Zero false" must not be read as "stayed silent".
- Recount the result from the raw records with your own short script. Mark numbers you could reproduce only approximately.
- Save scores and verdicts per candidate, so that another rule can be tried without a new run.
- Take the cost from the log of these runs, not from the provider's total of the day.
