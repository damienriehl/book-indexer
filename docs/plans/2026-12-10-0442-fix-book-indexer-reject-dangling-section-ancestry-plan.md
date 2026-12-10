---
title: Reject Dangling Section Ancestry - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Reject Dangling Section Ancestry - Plan

## Goal Capsule

Keep evidence hits with incomplete section ancestry out of verifier results. Deliver one local commit for the orchestrator to review.

## Product Contract

### Problem Frame

The parent walk stops when a referenced row is missing and returns the section references it already collected. The verifier accepts any nonempty path, so a valid-looking suffix can enter evidence despite an incomplete chain.

### Requirements

- R1. Return an empty path if any non-null parent ID points to a missing row.
- R2. Preserve exact root-to-leaf ordering, chapter filtering, and support for roots with null parents.
- R3. Preserve the existing cycle and depth errors.

## Planning Contract

### Key Technical Decisions

- KTD1. Handle a missing row at the existing lookup in the resolver. The verifier's empty-path guard already skips that hit.

## Implementation Units

### U1. Reject incomplete paths at lookup

- **Requirements** R1, R2, and R3.
- **Files** `src/book_indexer/verify/section_path.py` and `tests/unit/verify/test_section_path.py`.
- **Approach** Apply KTD1 using the existing in-memory SQLite fixture.
- **Execution note** Run the new tests against the original resolver before changing it.
- **Test scenarios**
  - A leaf with a missing immediate parent resolves to an empty list. Insert the parent and assert the exact path in root-to-leaf order.
  - A leaf with a present parent and a missing higher ancestor resolves to an empty list. Insert the missing root with a null parent and assert the exact full path.
  - A complete six-row chain raises the existing depth error. Keep the existing checks for cycles, valid paths, and a missing starting row.

## Verification Contract

Run `tests/unit/verify/test_section_path.py` serially with `--noconftest`, using the main checkout's installed Python and this worktree's `src` on `PYTHONPATH`. CI runs the full matrix.

## Definition of Done

Both dangling-chain cases expose the bug on the base resolver and pass with the fix. Commit the plan, tests, and fix locally and record verification in the untracked worker report.
