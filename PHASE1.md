# SupportLens retrieval pilot

Based on cf44a081b0398f5b4e622fd91fb06c8489592b85. This additive patch leaves the API, search, original labels and answer pipeline unchanged.

## Run in PowerShell

From the project root with the existing virtual environment, stop Uvicorn to free memory. Run each command separately.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src\compare_search.py
.\.venv\Scripts\python.exe src\retrieval_pilot.py
```

The first embedding run needs a model download. No Groq calls are made. Results are saved under evaluation/runs in a new ignored directory. A failed inference stops the run before any summary is written.

## Read the results

The original comparison measures topical hits. The pilot asks whether a single passage directly answers the question. Review evaluation/pilot.csv before interpreting the scores. Each control tests one support article. Each near miss includes a plausible wrong article in the distractor field. Gold denotes the single sufficient source. Empty gold indicates a request needing clarification or missing information. These eight cases are recorded for later response tests and excluded from all retrieval metrics.

The runner uses HybridSearch's existing RRF constant of 60 and depth 10. All seven documents fit in the union, so the per-method ranks can be recovered from one hybrid call. Revisit this assumption before increasing corpus size. BM25 may omit documents without matching tokens. No match counts as a miss. A missing top result is counted separately from two different top IDs.

In summary.json, divide hits by n for Hit@1. Recall@5 is the fraction with the single gold source in the first five. MRR@10 averages reciprocal gold rank, scoring a missing source zero. Each baseline's rrf_wins and rrf_losses count changes in top-one correctness against that baseline. Unchanged includes both correct and both wrong. Disagreements and near misses can overlap. Top ties count exact equal first and second fusion scores before the document ID tie-break.

In details.json, rankings run best to worst. Scores follow RRF order. Inspect every disagreement and every shared miss. Check whether the correct article reached the three passages sent to generation. These results measure retrieval only. The synthetic questions share seven fictional articles and are development examples. Reserve independent documents and queries for final testing. Do not tune and report on the same set.

## Reference run

See evaluation/pilot_reference for the original console output and pilot JSON. Linux CPU, Python 3.12, torch 2.16.0+cpu, transformers 5.27.1, sentence-transformers 6.2.0, rank-bm25 0.2.2. Torch and transformers differ from the project pins. No dependency files changed.

| Subset | BM25 | Semantic | RRF |
|---|---:|---:|---:|
| Original topical | 11/12 | 11/12 | 12/12 |
| Pilot direct evidence | 16/21 | 18/21 | 18/21 |
| Near misses | 10/14 | 11/14 | 11/14 |
| Different top IDs | 3/8 | 5/8 | 5/8 |

Six disagreements produced tied first-place RRF scores. ID order chose the gold source four times and lost twice. RRF rescued N05 versus semantic but lost N13. All three fusion misses (N03, N08, N13) placed gold second, inside the service's three-source window. Test whether the generator selects the right evidence before changing retrieval. Compare alternative tie rules on a separate set with frozen labels.
