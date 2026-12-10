---
title: Exercise the Editorial Locator Guard Without Editorial Data
type: test
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Exercise the Editorial Locator Guard Without Editorial Data

## Goal Capsule

Verify the editorial locator guard in every run of its invariant module using data defined in the tests. Deliver a local commit for the orchestrator to review.

## Product Contract

### Problem Frame

Check C in `tests/invariants/test_verify_is_sole_locator_source.py` defines its recursive scanner inside the repository fixture test. The test skips on `origin/main` because `fixtures/index_editorial_overrides.yaml` is absent, so the scanner has no exercised coverage there.

### Requirements

- R1. Exercise all six forbidden keys in nested mappings and lists, and assert paths that identify the offending entry.
- R2. Accept ordinary text values, including locator terms and section references in prose.
- R3. Keep the optional repository fixture check and route it through the same scanner as the synthetic cases.

## Planning Contract

### Key Technical Decisions

- KTD1. Extract the existing walk into a private helper in the invariant module. Preserve mapping-key checks and the current slash-delimited paths with bracketed list indices.

## Implementation Units

### U1. Cover and extract the editorial mapping walk

- **Requirements** R1, R2, and R3.
- **File** `tests/invariants/test_verify_is_sole_locator_source.py`.
- **Execution note** Add and run the synthetic tests before extracting the helper.
- **Test scenarios**
  - Place all six locator keys across nested mappings and multiple list positions. Assert the complete paths, including a nonzero list index.
  - Use allowed keys with locator terms as scalar and list values, plus a section reference in prose. Expect an empty result.
  - Keep the repository fixture check conditional on the fixture's presence and pass its parsed YAML through the helper.

## Verification Contract

Run the focused module serially with the main checkout's installed Python and this worktree's source before committing.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src" '/home/damienriehl/Coding Projects/book-indexer/.venv/bin/python' -m pytest --noconftest -q tests/invariants/test_verify_is_sole_locator_source.py
```

CI runs the full matrix.

## Definition of Done

The synthetic cases pass without the repository fixture, and the optional fixture check uses the shared helper. Commit the plan and tests together and record the baseline and final focused runs in the untracked worker report.
