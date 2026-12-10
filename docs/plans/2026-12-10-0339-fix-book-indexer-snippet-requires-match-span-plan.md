---
title: Require the Claimed Match in Evidence Snippets - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Require the Claimed Match in Evidence Snippets - Plan

## Goal Capsule

A snippet can support a citation only if every token position in the claimed match exists on its stated PDF page.

## Product Contract

### Problem Frame

In `src/book_indexer/verify/snippet.py`, nearby text can clear the 60-character floor even if the claimed match is absent. The verifier publishes that text as `verbatim_snippet`.

### Requirements

- R1. Reject reversed bounds and any absent position in the inclusive match span with `VerifierError`.
- R2. For valid spans, preserve surface text, same-page windows of ±30 then ±50 tokens, and the 60-character minimum.

## Planning Contract

- KTD1. Read token indices with the existing same-page snippet rows. The corpus schema guarantees unique positions per page. Count only integer positions inside the claimed span, since SQLite can also store fractional values in this column. Use the rows from the same query for validation and rendering.
- KTD2. A gap inside the claimed span invalidates the match. The surrounding context can still contain gaps.

## Implementation Units

### U1. Validate the span before accepting snippet text

- **Requirements** R1 and R2.
- **Files** `tests/unit/verify/test_snippet.py` and `src/book_indexer/verify/snippet.py`.
- **Execution note** Extend the existing in-memory SQLite tests and run them against the old builder before editing production code.
- **Test scenarios** Reject a stale start or end beside long context, even with the missing token on another page. Reject a span with surviving endpoints and a missing interior position, including a fractional substitute. Reject reversed bounds beside long context. Verify a valid page-edge match widens to ±50 when ±30 falls short. Keep coverage for clipping and the character floor.

## Verification Contract

Run the focused tests with `--noconftest` through the main checkout's installed Python and this worktree's `src` on `PYTHONPATH`. Run the documented pytest suite serially in chunks before committing. Compare each failure with the base under the same conditions. Run the contribution guide's Ruff and Pyright checks.

## Definition of Done

The new rejection cases fail on the old builder and pass with the fix. The full suite shows no new failures. Commit the plan, tests, and fix locally and record the evidence in the untracked worker report.
