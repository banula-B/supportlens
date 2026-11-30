# SupportLens — Evaluation Guide

## Purpose

SupportLens includes an end-to-end conversation evaluation runner. It sends test questions to the running local API, checks the returned responses, and saves detailed reports.

The evaluation dataset contains eight scenarios and 15 turns.

## Start the API

Activate the project virtual environment and run:

```powershell
python -m uvicorn api:app --app-dir src --host 127.0.0.1 --port 8000 --workers 1
```

Keep this terminal open.

## Run evaluations

Open a second terminal, activate the same environment, and navigate to the project root.

Run the default smoke test:

```powershell
python -u src\evaluate_conversations.py
```

Run a multi-turn account conversation:

```powershell
python -u src\evaluate_conversations.py --case account_followup
```

List available scenarios:

```powershell
python src\evaluate_conversations.py --list
```

Preview the complete evaluation without making API requests:

```powershell
python src\evaluate_conversations.py --all --dry-run
```

Run the complete development evaluation:

```powershell
python -u src\evaluate_conversations.py --all
```

The complete evaluation can require up to 37 hosted model calls. Use it only when sufficient provider quota is available.

The runner does not retry failed requests. It stops on a processing error and records unattempted turns separately. Do not repeatedly retry HTTP 429 errors.

## Understand the reports

Each run creates a unique directory under `evaluation/runs/`.

- `results.json` contains questions, conversation history, actual responses, automated checks, latency, and human-review fields.
- `summary.md` contains evaluation counts, denominators, latency statistics, and review instructions.

An automated PASS checks the response contract. It does not prove factual accuracy, completeness, or semantic support.

For each completed response, inspect the answer against the original support documents. Human-review fields are initially empty and should be completed only after review.

## Offline tests

Run the offline regression tests:

```powershell
python -m unittest discover -s tests -v
```

These tests use mock responses and do not consume hosted model quota.

Current test suite: 12 tests.

## Current evaluation limitations

- The dataset is a small development regression set, not a held-out benchmark.
- The knowledge base contains seven fictional support documents.
- The generator and verifier can share model blind spots.
- Provider quotas, network errors, and service availability can interrupt live evaluations.
- Automated contract passes must not be reported as answer-accuracy scores.

## Resource management

The local embedding model runs on CPU. Use one API worker on memory-constrained machines.

Avoid running multiple model-heavy processes simultaneously.