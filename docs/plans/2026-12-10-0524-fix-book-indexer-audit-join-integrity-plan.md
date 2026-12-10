---
title: Fail clearly on ambiguous evidence ledger joins
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Fail clearly on ambiguous evidence ledger joins

## Goal Capsule

An audit bundle either reports the ambiguous identifier with enough context to locate it or emits the same bytes as before for valid inputs. Validate join inputs in the audit renderer (KTD1). The task and repository guidance govern this single local change. The orchestrator owns delivery.

## Product Contract

### Summary

Use the existing renderer error to report duplicate section references and missing or duplicate evidence row IDs.

### Problem Frame

At `66201fd`, section indexing silently overwrites repeated references. A missing ledger ID causes a sort failure, and duplicate IDs survive sorting.

### Requirements

- R1. Raise `RenderError` for a duplicate section reference and name that reference.
- R2. Raise `RenderError` for a missing or null ledger row ID and give the row's position in the input. Raise the same error for a repeated ID and name the ID.
- R3. Preserve the missing-section diagnostic and byte-stable outputs for valid inputs.

## Planning Contract

- KTD1. Check section references while building the lookup and validate ledger IDs in input order before attaching bounds. Phase 4 supplies row IDs in `src/book_indexer/assembly/tree.py`. Keep the existing sort, field copy, and serialization in the renderer.

## Implementation Units

### U1. Validate audit join identifiers

**Goal**  Enforce R1–R3 through the normal audit bundle path.

**Files**  `src/book_indexer/render/audit.py` and `tests/unit/render/test_audit.py`.

**Approach**  Apply KTD1 where the SQLite sections payload meets the JSON ledger. Reuse the synthetic fixtures so the tests exercise the same join as the bundle builder.

**Execution note**  Add the regression cases first and confirm the old implementation fails them.

**Test scenarios**

- Duplicate a section reference in SQLite with distinct bounds. Building the bundle raises `RenderError` and names the reference.
- Remove an ID, set an ID to null, or repeat an ID in the synthetic ledger. Enrichment raises `RenderError` and identifies the input row position or duplicate ID.
- Assert the existing message when a row refers to an unknown section.
- Build twice with the valid fixture and check all three artifacts for byte equality. Check the joined bounds and compare the valid bundle against the base.

## Verification Contract

Run the focused non-live audit tests and the full pytest suite documented in `CLAUDE.md` using the installed environment offline. Run the contributing guide's local checks and compare failures with the base under the same conditions.

## Definition of Done

The three identifier defects produce actionable errors, the valid bundle matches the base, and the worker report records local commits, gate results, and any remaining host checks. Keep the diff focused on the plan, production validation, and tests.
