---
title: Collapse Duplicate Page Hits - Plan
type: fix
date: 2026-12-10
product_contract_source: ce-plan-bootstrap
---

# Collapse Duplicate Page Hits - Plan

## Goal Capsule

Readers see one citation for each run of consecutive pages, and every contributing evidence ID remains traceable. Group exact folio labels as described in KTD1. Deliver local commits in the assigned worktree for the orchestrator to review. If the fix already exists on `origin/main`, stop and record the evidence.

## Product Contract

### Problem Frame

The page-range renderer compares individual hits for adjacency. Two hits on page 78 followed by page 79 render as both a singleton and a range starting at 78. The renderer also accepts Unicode digit-like labels via `isdigit()`, which lets labels such as `²` reach `int()` and raise an error.

### Requirements

- R1. Group repeated hits by exact ASCII-digit folio label within each section. Render consecutive pages as a range and standalone pages as singletons.
- R2. Carry every contributing evidence ID in folio order, with ascending evidence ID within a folio. Input permutations produce equal output.
- R3. Keep non-Arabic hits individually rendered and preserve the existing NBSP and en dash format.

## Planning Contract

- KTD1. Key the Arabic groups by the original label and sort them by numeric value, then label. Exact labels with the same numeric value remain distinct, and the numeric value controls adjacency.
- KTD2. Order sections and folios from the validated IR fields. Use the ASCII digit predicate before numeric conversion and pass the ordered groups to the existing formatting helpers. This keeps display text out of classification and ordering.

## Implementation Units

### U1. Group page hits before collapsing ranges

- **Requirements** R1, R2, and R3.
- **Files** `src/book_indexer/render/range_collapse.py` and `tests/unit/render/test_range_collapse.py`.
- **Approach** Use the existing locator factory and formatting helpers. Add regression tests and observe their failures before changing the renderer.
- **Test scenarios** Exercise a duplicate 78 followed by 79 and 80 across input permutations. Assert one range with the exact text and evidence tuple. Check that duplicate singletons group within their own section, exact labels such as 078 and 78 stay distinct, and repeated non-Arabic hits and digit-like Unicode folios remain separate with their evidence.
- **Verification** Run the focused acceptance tests and the full suite specified below.

## Verification Contract

Run `scout_pytest "$SCOUT_REPOS/book-indexer/.venv/bin/python" tests/unit/render/test_range_collapse.py` or invoke pytest directly from the same installed environment if the scout helper is unavailable. Run the full suite documented in `CLAUDE.md` through the installed interpreter with this worktree's `src` on `PYTHONPATH` before each commit. Use `-p no:xdist` and run one test directory at a time to stay within the worker's memory limit. Check any failures against the base under the same offline conditions.

## Definition of Done

The focused suite passes and the full suite has no failures introduced by this change. Leave the plan and fix in focused local commits and record the results in the untracked worker report. Keep the worktree free of scratch setup and generated files.
