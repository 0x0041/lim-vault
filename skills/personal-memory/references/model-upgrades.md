# Replacing the embedding model or the reranker

Two models decide what recall finds: embeddings choose the candidates, the reranker decides which survive. Replace one at a time. No concrete choice is recommended here: it depends on language, hardware and on what may leave the machine.

## Is the model the problem?

Take the misses apart by level first (`precision-and-review-gate.md`). A new model helps in two cases:

- the right record is among the candidates, but the reranker scores it like the irrelevant ones: a stronger reranker;
- the right record is so far by meaning that it never becomes a candidate: a stronger embedding model.

It does not help when the answer was in a piece of the document that was never shown. Repair the text of the pair first; it is cheaper.

## Choosing a candidate

- Public tables narrow the list, your own set decides. Look for results in your language, not for the English average.
- Small models of one size class are often close to each other. Replacing small with small is rarely worth a rebuild of the index.
- Check the licence of the weights. Some popular rerankers are non-commercial and cannot go into something you ship.
- Compare quality first, price second. For one person's recall the cost difference is usually small; the difference in misses is not.

## A remote model

**Consent.** Remote embeddings and reranking send personal records and questions to a third party. The owner says "yes" to a concrete step, knowing the volume, the cost and the provider's terms on retention. The key stays in the secret environment, never in a configuration file, a log or an answer.

**The connection**

- Read in the source of the client what it demands from a response. A client may compare the `model` field literally, while a router returns the name in another spelling. A small local adapter that forwards the request and restores the name solves this, and keeps the key out of the client's configuration.
- Test with one request of exactly the client's shape, sent to the adapter. The client may replace every error with one general line.
- Know the client's time limit and its limits on request and response size. A retry that does not fit into the time limit is useless.

**One provider.** A router may send the same text to different providers. Their vectors for one model are close but not equal, and candidates at the edge change places between runs. Measure the providers, fix one fast one without fallbacks, and treat its failure as a failure.

**Batches.** Response time grows with the total length of a request, not with the number of texts. Limit a batch by both and measure where the time limit is reached. Put the results back in input order. Cut an over-long text at the end of a sentence or paragraph; never cut inside a prepared chunk.

**Too many requests** is a queue. Keep a limit on parallel calls below the point you measured, wait for the pause the provider names, ask again. A pause of the whole channel spoils every question that falls into it.

**No silent substitute.** If the service fails after retries, mark the answer as degraded. Another model as a quiet fallback has another scale: the floors no longer fit and a measurement mixes two systems.

## The scale changes with the model

Scores of different rerankers are not comparable. A value that means "certainly relevant" for one is noise for another. Calibrate again after a change of:

- the reranker or its instruction;
- the text it sees (head of the note, snippet, whole chunk, another cut);
- **what is indexed.** Taking noise out of the index can lower the floor, because the floor was held up by that noise.

Constants chosen on the old scale must be reviewed too, such as quotas and pool size: true records may drop out before the false ones, with no error anywhere. What happens before the reranker can be simulated on the saved candidates of a calibration. A new run is needed only when the model or the text it sees has changed.

If a test compares the live floors with a calibration file, point it at the new file in the same pass.

Vectors of two embedding models cannot live in one index. Compute all of them again.

## Trying a candidate without touching the live system

The gateway reads the live `relevance.json` on every recall, so do not edit it for a trial.

1. Copy it to the scratch directory and change `rerank.model` in the copy.
2. `scripts/run-eval-alt-config.py --config <copy> --show`: live and substituted settings must differ as intended.
3. Calibrate through the wrapper and put the proposed floors into the copy.
4. Measure through the wrapper, with separate `--baseline` and `--report`. A copy of the live baseline under another name shows regressions against the current model.
5. Compare by one rule: hits at zero false hits, on the same sets.
6. Take the cost from the provider's usage counter before and after the run. A day of calibrations costs many times more than a day of use; do not read it as the monthly price.

Do not point `HERMES_HOME` at a sandbox for this: the graph and the facts depend on it, and the run would measure an empty memory.

## If two runs disagree

Look in this order:

1. **Degraded questions.** One failed call can move a question to another channel or scale. Such misses come in groups.
2. **The index** was updated during the run.
3. **Ordering.** Ties must be broken by a stable key, and sets sorted before they are walked. Test with several values of `PYTHONHASHSEED` and saved responses: candidates and results must match exactly.
4. **The service.** Two answers for one text may differ slightly. Only candidates right at the edge can move.

## Order of work

1. Agree with the owner separately on downloading a model and on a remote provider.
2. Freeze the code and the question set. Take the numbers of the day with the old model.
3. Snapshot the state, pause the jobs, open the review gate.
4. **Back up the index:** `$HOME/.config/qmd/index.yml` and a copy of `$HOME/.cache/qmd/index.sqlite` made with the `.backup` command of `sqlite3`, checked with `PRAGMA quick_check`. A forced re-embedding deletes all vectors first; if it breaks off, only the copy brings them back.
5. Reranker first: it needs no rebuild. Then embeddings.
6. After an embedding change fill in the vectors of the facts (`waiting: 0`) and of all documents (`qmd status`, nothing pending). Do not calibrate or measure before that: with vectors missing, vector search may refuse to work.
7. Calibrate, apply the floors, restart the processes that hold the old code or settings, make one live probe, then measure twice.
8. Write the numbers into the journal and the stack description. Keep the old model and the old index until the new one is accepted.

**Rolling back the index:** move the live file with its `-wal` and `-shm` aside, put the copy in place, restore `index.yml`, check the number of vectors, and run one `qmd vsearch` with a known answer.
