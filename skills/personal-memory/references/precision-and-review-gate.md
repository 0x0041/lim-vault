# Relevance floor, measurement, question sets, doctor, review gate

File names below belong to the `lim-graph` plugin unless a path says otherwise. The gateway loads the plugin once: after an edit of its code the gateway must be restarted, otherwise the session uses the old code while the measurement uses the new.

This file carries the method. Working values depend on your models, language and records: calibrate them, do not copy them.

## The relevance floor

- Candidates are collected first, scored by the reranker, cut below the floor, and only then trimmed to the top places. The next survivor moves up into a freed place.
- There is one floor per kind of source: facts used as seeds, graph neighbours, documents, sessions. Defaults are in the code, overrides in `~/.hermes/lim-graph/relevance.json`. A missing file is not a defect.
- Every entry carries `relevance`. `nothing_found: true` means that no fact or document survived. Sessions are a separate list and never make a "found": a session that began with a greeting is honestly relevant to a greeting.
- If the reranker does not answer, the output says so (`relevance_filter: unavailable`). An unfiltered list must never look like a filtered one, and a silent "zero false hits" is worse than an error.
- Status is not relevance. A withdrawn record scores high on a question about the present, so it is removed by its status line, not by the floor. A "candidate" stays, with its mark.

### Setting a floor

1. Collect the candidates for all questions and all negatives, before trimming.
2. Score them and label true and false by the expectations.
3. Take the smallest floor with no false hit on the negatives, plus a small margin, because the score of one and the same pair wanders slightly between calls.
4. State its price in lost hits. "Zero false hits" is not free, and the owner should see both numbers.

Use the negatives of every set you have. Calibrating on half of them leaves the false hits of the other half above the new floor.

Look at who holds the floor, not only at its value. If the highest false score comes from a note that quotes the negative question, the floor rests on an artifact: take such notes out of the index and calibrate again. Do not edit the question set to get a nicer number.

`scripts/floor_sweep.py <calibration.json> <key> <floors>` recounts hits and false hits for any floor from the saved scores, without calling the model. It answers "is this odd number a fit?": on a flat stretch the hits do not change, so the rule about false hits decides.

Scores of one text do not depend on what else is in the pool. If the score of the same pair moved between runs, the text or the model changed, not the depth of the pool.

### Near-answers: a reader below the floor

A near-answer has the topic but not the detail. A reranker scores it like an answer, so moving the floor cannot separate the two; raising it only loses true records. Telling them apart is the work of a reader, a model that reads the text.

- Everything above the floor passes as it is. The reader looks only at the grey zone below it and may add, never remove.
- For each candidate it returns a verdict (answer, partly, no), a quote and the record id, not an answer in its own words.
- Accept the scheme by the lower part alone: how many hits it added, how many false ones it brought. Test it on labelled negatives first. A cheap model may call near-answers "answers", and then it adds noise.
- Save the verdicts to a file, so that another rule can be tried without a new run.

## Not a question to the memory

Greetings, thanks, bare commands, questions about the outside world and requests for general advice should be stopped before the search, with an empty answer and a reason. No floor cures these: true records with low scores sit right next to them.

- Build the gate from closed lists of forms and topics. "There is no I, you or our in the question" is not a sign: short questions about the owner's own decisions often have no pronoun.
- Accept it only if it stops none of the real questions. Test it on the real set, not on invented phrases.

## Routes and sections

Memory is divided into sections (notes, tasks, journal, research, system, library), and the type of the question chooses where to look. A question of unclear type searches the widest.

- Raw research sources and the library are searched only when documents are asked for. In the common pool they are the main source of noise.
- Limit how many results may come from one folder, so that one long journal does not fill the top. Files in the root of a collection have no folder: exempt them, or the limit cuts the whole collection.
- Check what the caller really passes. A condition placed on an argument that never arrives looks applied, keeps the tests green and changes nothing.

## Taking a miss apart

Before blaming the search:

1. **Is the expectation valid?** A question that expects a closed or merged fact is right to miss.
2. **Search one collection alone.** If the record comes first there and is lost in the merged result, the pool is the problem.
3. **Try the other spelling:** another alphabet, a transliteration, another name of the thing.
4. **`-n` is not a promise.** Asking for 40 results may return 25. Do not conclude "not in the top N" from a number you did not check.

Then name the level:

| Level | What happened | How to see it | What to repair |
|---|---|---|---|
| L0 | the record cannot be found at all | the fact has no vector; the document is pending in `qmd status`; the file is outside the collection | the index |
| L1 | it never reached the reranker | collect candidates with the same code the live search uses and look for the record | route, pool size and quotas, the query, the meaning threshold |
| L2 | it was scored and cut | its score and its place by score | if the score is lower than that of false records, look at the text of the pair and at the model; the floor is not at fault |

A frequent L2 case: the document is in the pool, but the reranker saw a piece without the answer, such as its head or a neighbouring chunk. Compare the score of the piece that was sent with the score of the piece that holds the answer. A general repair is to send the piece that shares most word stems with the question.

Report a series of misses by level. "Why does it not grow" is answered by the level, not by the average.

**Repairing.** One channel per pass. Try it with a small script through the real entry point (`docs.lookup`, `core.recall`) and keep the full measurement for acceptance. A correction found on one miss is written as a mechanism of its class and accepted on questions of that class that were not used to find it.

## The recall measurement

`sh <lim-graph>/eval/eval.sh` writes `eval/eval-report.md`. Code 0 passed; 1 regression (a new miss, a false hit); 2 broken (a channel fell, a database did not open, the set or the baseline was tampered with).

**Channels.** Read each number with its own denominator:

- `hit@5`: at least one expectation in the top five; `recall_all@5`: all of them, which is stricter.
- The document channel is meaningful only over questions that expect a document. Over all questions it looks weak by construction, because a fact question cannot be answered from documents.
- A plain word-search line (BM25) over the same route shows whether vectors and the reranker earn their cost. Compare with it, not with an absolute number.
- The union "found by any channel" is counted by a script from the table of the report. If it equals the strongest channel, the weaker one adds nothing on this set.

**Before a run**

- The index is quiet: the modification time of the qmd index does not change over 10-15 seconds, and nothing is pending.
- Nobody edits notes: an edit starts an index update under the first questions.
- The code is final. A run made before the last edit cannot be compared with later ones.

**Running in parallel** is normal and saves most of the time. The number of parallel calls has two limits: not below what the workers need, not above the point where the provider answers "too many requests".

**Reading the result**

- A run with a non-empty `degraded` list does not count. If the report does not print it, count the marks in the log. The same goes for calibration: mixed scales give a meaningless floor.
- Two runs that agree to the question are enough. While they disagree, first look for a degraded channel, then for an index update, then for a tie at the edge of the top. "The set is noisy" comes last.
- A question that only the vector channel can close may flicker with unchanged code. Mark it as a known miss or replace it.
- Sampling error is large on small sets: the half-width of the 95% interval is 1.96·√(p·(1−p)/n), about ±11-14 points on 50 questions. Do not announce a difference smaller than that.
- Accept a change by the number and the list of misses together. A better total can hide a new miss.
- Split the total by origin of the questions. One average can hide that real questions are all found and an artificial block pulls it down.

**A silent run is not a hung run.** Look for a child process with the current question in its command line, or sample the stack of the main thread; waiting on a pipe of a living child is work.

**Baseline.** `eval/baseline.json` is written only by a run with code 0. For a comparison of the day pass your own `--baseline` (its path must be inside `eval/`) and your own `--report`, and leave the live files alone. Both are written at the end of the run, so name both. Do not copy `eval/` elsewhere: its scripts import the package by relative path. After an intended improvement let a passing run write a new baseline, and move the old one to `eval/baseline-history/`.

**Changing the question set.** Close the open review diff first, move the whole old set aside (questions, negatives, baseline, report), then put the new files in place. An old baseline against a new set ends with code 2.

## Building a question set

- **At least 100 questions.** On 50, one question is worth 2 points.
- **From real use:** session history, decisions, the archive. The wording is the owner's; the expectation is the record that really answered.
- **Paraphrase naturally.** Do not order "use no word that appears in the record": people rarely ask like that. Such a block measures the limit of the vector channel; keep it apart with a number of its own.
- **Balance the types.** If a third of the set is decisions, the number describes decisions.
- **Expectations:** `fact:<id>` in force, `note:<file stem>`, `doc:<collection>/<path>`. One fact behind two questions is usually a duplicate.
- **Negatives** are questions the memory cannot answer. Prove each in three ways: word search over all collections, vector search, a search of the fact store. If any finds an answer, it is not a negative. Include some closed facts without a replacement.
- **Keep the set out of the index.** Question texts leak into the turn log, reports and task notes, and then a question finds itself. Exclude those sections and check before accepting numbers.
- **Keep part of it closed.** Questions used for tuning no longer prove anything.
- **Check before every run:** `scripts/verify-question-set.py <set.tsv> ...`. Whoever collected the set returns a claim; run the check yourself.
- Tests of the harness use a small set built into the test. Ids of the live set in a test turn red at every change of the set.

## Checking a rule for fitting

- Remove patch-like rules one at a time and measure. A loss of one question or none: the rule served its own case, drop it. A loss of several: there is a mechanism behind it, restate it in general terms.
- Test a filtering rule on all negatives of all sets.
- The strength of a claim equals the strength of the set. "Better than others" needs fresh questions and simple baselines: word search alone, and the same stack without the reranker.

## The doctor

`scripts/lim-memory-doctor [--quick] [--layers a,b] [--json]` at the root of this repository. It writes a report to `~/.hermes/logs/doctor/` and a line to `doctor.log`.

- An old or broken measurement is a failure. Code 1 of the measurement is a warning only when its sole cause is false hits already known to the baseline.
- `--quick` does not open the graph or the models; those layers are reported as "not verified".
- What it cannot see from its own process, such as the age of the gateway or live history search, check with the session tools.

## The review gate for core edits

`scripts/lim-memory-review begin | diff --out <file> | done --expect <sha256>,... --reviewer <id> | adopt ... | status`

- `begin` takes the baseline once per pass. A second `begin` switches it and breaks the acceptance of the open diff.
- `done` accepts the whole open diff as one list: every changed and every new file, including edits by others since the baseline. Take the hashes from the output of `diff`.
- A file that disappeared counts as deleted and stops the gate. Put it back, then repeat.
- `adopt --note` works only while the registry is empty.
- A new plugin of the core is added to the list in `limgraph/review.py` in the same pass, otherwise it lives without review.
- **Brief the reviewer.** Name the parts of the diff that are noise, such as baselines and reports. Forbid changing code, live configuration, index and memory, and limit paid calls. Otherwise the check runs on the live system.
