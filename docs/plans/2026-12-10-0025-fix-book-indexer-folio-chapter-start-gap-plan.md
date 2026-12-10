---
title: Keep inferred chapter-start pages unnumbered - Plan
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Keep inferred chapter-start pages unnumbered - Plan

## Goal Capsule

A PDF with one suppressed folio between confident anchors resolves without duplicate folios and records why the affected page is unnumbered. Use the Tier 3 fallback in KTD1. The task and repository guidance govern this local change. The orchestrator owns delivery.

## Product Contract

### Summary

Apply the documented chapter-start convention to longer intervals with one suppressed folio.

### Problem Frame

The fallback in `src/book_indexer/ingest/folio_resolver.py` skips the first interior page only when it is the sole interior page. In longer intervals the first inferred folio duplicates the left anchor, so the monotonicity check rejects the map.

### Requirements

- R1. When same-style anchors imply one omitted folio and there is no identifiable blank page, leave the first interior page unnumbered and infer consecutive folios for the remaining interior pages. Audit those decisions as `chapter_start_or_blank`.
- R2. When exactly one interior page is physically blank in the same kind of interval, omit that page and audit it as `blank_page`. Audit the remaining inferred folios as `chapter_start_or_blank`.
- R3. For an ordinary contiguous interval with text on every page, infer all interior folios and audit them as `contiguous_fill`.

## Planning Contract

- KTD1. Remove the interval-length restriction on skipping the first interior page in the existing fallback. Its audit reason already tells Tier 4 to preserve the omission. Covers R1.

## Implementation Units

### U1. Correct Tier 3 suppression

**Goal**  Resolve and audit all four interval examples.

**Requirements**  R1–R3.

**Files**  `src/book_indexer/ingest/folio_resolver.py` and `tests/unit/test_folio_resolver.py`.

**Approach**  Create in-memory PyMuPDF documents with body text and isolated margin folios. Use the production extractor and resolver with explicit y-band cutoffs so the anchors exercise Tier 2.

**Execution note**  Run the regression and its controls against the original resolver before changing the fallback.

**Test scenarios**

| Interval | Expected folios by PDF page | Interior audit reasons in order |
| --- | --- | --- |
| One interior page | 10, null, 11 | `chapter_start_or_blank` |
| Two interior pages | 10, null, 11, 12 | `chapter_start_or_blank`, `chapter_start_or_blank` |
| Two interior pages with a blank on page 2 | 10, 11, null, 12 | `chapter_start_or_blank`, `blank_page` |
| Two contiguous interior pages | 10, 11, 12, 13 | `contiguous_fill`, `contiguous_fill` |

**Verification**  Compare the complete resolved map and the emitted audit rows. Confirm that anchors come from Tier 2, filled pages come from Tier 3, and omitted pages have no winning tier.

## Verification Contract

Run the acceptance selection for `tests/unit/test_folio_resolver.py` and `tests/unit/test_y_band_detector.py`. Before each commit, run the documented full pytest suite using the installed environment offline. Compare any failures with the assigned base under the same conditions. Run the contribution guide's lint, format, type, and invariant checks.

## Definition of Done

The longer interval fails before the fix and all four examples pass afterward. Keep the plan, resolver change, and regression tests in focused commits. Record the exact test results and remaining orchestration steps in the untracked worker report.
