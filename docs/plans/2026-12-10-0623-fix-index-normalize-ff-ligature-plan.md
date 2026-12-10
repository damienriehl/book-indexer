---
title: Match words containing the ff ligature - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Match words containing the ff ligature - Plan

## Goal Capsule

Words printed with an ff ligature should match searches using the plain spelling. Use the existing lookup normalization (KTD1). Deliver one focused local commit for the orchestrator's review.

## Product Contract

### Summary

Expand U+FB00 for lookups on fresh corpus builds. Existing corpus data would need to be rebuilt to pick up the new lookup form.

### Problem Frame

At `origin/main` (`4687f62`), the map in `src/book_indexer/ingest/normalizer.py` covers U+FB01 through U+FB06. A word containing U+FB00 keeps that glyph in its lookup key and differs from its plain spelling.

### Requirements

- R1. Fold U+FB00 to `ff` in `normalize()`.
- R2. Preserve the U+FB00 glyph in evidence text produced by `canonicalize_text()`.

## Planning Contract

### Key Technical Decisions

- KTD1. Add the mapping to `LIGATURE_MAP`. Corpus tokenization and query tokenization both use `normalize()`, which already reads the map. `canonicalize_text()` uses its own set of invisible characters to strip.

## Implementation Units

### U1. Expand and test U+FB00

- **Goal** Give ligatured and plain words the same lookup key while retaining the source glyph for readers.
- **Requirements** R1–R2.
- **Files** `src/book_indexer/ingest/normalizer.py`, `tests/unit/test_normalizer.py`, `tests/property/test_normalize_idempotent.py`, and `tests/property/test_ligature_expansion.py`.
- **Approach** Use KTD1 and include U+FB00 in the existing ligature range checks.
- **Execution note** Write and run the tests before changing the production mapping.
- **Test scenarios** Normalize synthetic `oﬀer` and `offer` to the same key, `offer`. Canonicalize `oﬀer` and expect the original glyph. Exercise U+FB00 alongside the other ligatures in the existing property tests.
- **Verification** The regression fails on the original implementation and all focused tests pass after the fix.

## Verification Contract

Run the three listed test modules serially with the task's offline `scout_py` helper and `--noconftest`. The worker reports exact outcomes and any base failures. The orchestrator runs the full suite documented in `CLAUDE.md`.

## Definition of Done

The plan, fix, and regression tests are committed together. The untracked worker report records the commit, test evidence, and remaining checks.
