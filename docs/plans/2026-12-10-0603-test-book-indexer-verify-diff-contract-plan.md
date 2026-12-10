---
title: Pin the review diff contract with synthetic index trees
type: test
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Pin the review diff contract with synthetic index trees

## Goal Capsule

Give reviewers a regression check for which index changes count as drift. Use one focused unit test module (KTD1) and deliver the local commit and test evidence to the orchestrator.

## Product Contract

### Summary

Exercise additions, removals, and edits to synthetic index entries. Assert that evidence ID renumbering and locator reordering each produce an empty diff.

### Problem Frame

The verified `origin/main` at `d5431c4` has no direct tests for `diff_index_trees()` or `fields_changed`. The function supplies the removed and changed entry counts that govern the drift exit status in `src/book_indexer/cli/subcommands/verify.py`.

### Requirements

- R1. Assert that the diff returns full new entries in `added` and full old entries in `removed`.
- R2. Assert that locator and variant edits are reported independently and together. Each change contains `canonical`, `old`, `new`, and `fields_changed`.
- R3. Assert that evidence ID renumbering and locator reordering independently leave all three diff lists empty.

## Planning Contract

### Key Technical Decisions

- KTD1. Call `diff_index_trees()` with synthetic dictionaries shaped like the verifier's decoded JSON. The helper's docstring in `src/book_indexer/cli/differ.py` defines the expected response, and the tests can exercise it without a corpus or PDF.

## Implementation Units

### U1. Characterize the review diff

- **Goal** Verify the review diff at the function boundary.
- **Requirements** R1–R3.
- **File** `tests/unit/test_index_tree_diff.py`.
- **Approach** Use explicit expected dictionaries and isolate each field change. Follow KTD1.
- **Execution note** Write the tests first and run them against the current implementation.
- **Test scenarios**
  - Compare trees with one added entry, one removed entry, and one shared entry with both fields edited. Assert the complete result, including both snapshots and `fields_changed` equal to `["locators", "variants"]`.
  - Change only the section reference or only the folio and expect `["locators"]`. Change only a variant and expect `["variants"]`.
  - Renumber evidence IDs in place, then in a separate case reverse two distinct locators with their evidence IDs intact. Expect an empty diff in each case.
- **Verification** All scenarios pass serially with the installed Python and the worktree source on `PYTHONPATH`.

## Verification Contract

From the worktree root, run the focused module before committing. CI runs the full matrix.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH="$PWD/src" \
  '/home/damienriehl/Coding Projects/book-indexer/.venv/bin/python' -m pytest \
  --noconftest -q tests/unit/test_index_tree_diff.py
```

## Definition of Done

The plan and passing tests are in a focused local commit. The untracked worker report records the base, test results, and remaining CI verification.
