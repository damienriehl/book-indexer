---
title: Keep Phrase Matches Within One Contiguous Section
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Keep Phrase Matches Within One Contiguous Section

## Goal Capsule

Each citation for a phrase points to consecutive body tokens in one section on one page. Apply the shared window check in KTD1 and hand the focused local commit to the orchestrator. Stop if the fix already exists on `origin/main`.

## Product Contract

### Problem Frame

The matcher slides over filtered body rows. Two surviving rows can come from different sections or have a footnote between them, yielding a phrase citation even though the source positions are interrupted.

### Requirements

- R1. Every exact, lemma, and acronym window occupies consecutive token positions in one section on one page. An intervening filtered token or section boundary breaks the match.
- R2. Ordinary line wrapping in one section preserves a phrase match. Single-token matching, exact then lemma then acronym precedence, and page/token order remain stable.

## Planning Contract

- KTD1. Check the original page-local token index and section ID on each row before comparing its text. Share this check across canonical and acronym windows. Check each acronym at its own length so a single-token variant can still match when a longer canonical window crosses a boundary.
- KTD2. Keep the existing SQL page ordering and body filter. The ingest schema guarantees unique token positions within each page, and original positions expose gaps after filtering.

## Implementation Units

### U1. Enforce continuity before comparing phrase text

- **Requirements** R1 and R2.
- **Files** `src/book_indexer/verify/matcher.py` and `tests/unit/verify/test_matcher.py`.
- **Approach** Add tests against the current matcher first, then apply the common continuity check to both scan paths.
- **Test scenarios** For each mode, reject consecutive tokens from adjacent sections and same-section tokens separated by a footnote. Include a section transition inside a window whose endpoints share a section. Verify a phrase with tokens on different visual lines matches at the expected offsets, and verify a single-token acronym can win at the start of a broken canonical window.
- **Verification** Run the matcher tests first on the existing matcher and again after implementation. Preserve the existing page, single-token, precedence, and ordering coverage.

## Verification Contract

Run `python -m pytest -q -p no:cacheprovider tests/unit/verify/test_matcher.py` with the main checkout's installed interpreter and this worktree's `src` on `PYTHONPATH`. Run every suite directory serially in chunks before committing, including the architecture invariants. Compare any failures with the base under the same conditions. Run the Ruff and Pyright checks documented in `CONTRIBUTING.md`.

## Definition of Done

The regression cases expose the bug before the fix and pass afterward. The full suite has no new failures. Commit the plan, tests, and fix locally and leave the untracked worker report with verification counts and any outstanding gates.
