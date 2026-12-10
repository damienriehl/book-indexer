---
title: Keep the last usable corpus during rebuilds
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Keep the last usable corpus during rebuilds

## Goal Capsule

Keep the published `page_corpus.sqlite` readable while ingest builds its replacement. A failed rebuild leaves the existing file intact. A successful rebuild publishes the finalized corpus at the usual path.

## Product Contract

`run_ingest` currently passes the destination to `open_deterministic`, which unlinks the existing corpus before creating the schema. The pipeline also runs finalization after write failures, so a second exception can hide the first.

- R1. Publish the staged SQLite file only after all writes, finalization, and connection close succeed.
- R2. Preserve the original exception and close the staging connection on failure. Limit cleanup to the current run's staging files.
- R3. A retry publishes a readable corpus with the expected FTS matches and deterministic bytes.

## Planning Contract

- KTD1. Use a unique temporary directory beside the destination and atomically replace the destination with its finalized database. The parent keeps the rename on one filesystem and the directory gives each run ownership of its SQLite sidecars. Covers R1–R2.
- KTD2. Keep PDF processing and document close ahead of publication. Reuse the deterministic writer and finalize only after successful writes. Close on the error path and preserve the active exception. Covers R1–R3.

## High-Level Technical Design

The publication lifecycle is directional.

```text
Prepare PDF records → Write isolated corpus → Finalize and close → Replace destination
                           Failure at any step → Clean up owned staging files
```

## Implementation Units

### U1. Verify and implement SQLite corpus publication

**Files**  `tests/unit/test_corpus_publication.py`, `src/book_indexer/ingest/pipeline.py`, and `src/book_indexer/ingest/corpus_writer.py`.

**Execution note**  Run the new regressions against the original code before implementing KTD1 and KTD2.

**Test scenarios**  Build a prior synthetic corpus with the production writer. Stub PDF preprocessing and tokenizer construction at ingest. Inject failures in connection setup, schema creation, token insertion, finalization, and replacement. Confirm the original exception survives, the old file is byte-identical and searchable, the staging connection is closed, and other runs' files survive. Retry and query FTS5 for the expected new tokens. Rebuild again with the same input and compare bytes.

## Verification Contract

Run the three-file acceptance selection and the documented full pytest suite serially using the main checkout's virtual environment offline. Compare failures with the assigned base under the same environment. Run the documented Ruff and Pyright checks. Record the exact commands and results in the worker report.

## Definition of Done

The new tests reproduce the failure before the fix and prove safe publication afterward. The plan and implementation are in focused local commits and the untracked worker report gives the orchestrator the evidence needed for review.
