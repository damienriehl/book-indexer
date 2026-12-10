---
title: Validate deep cross-reference graphs without recursion
type: fix
date: 2026-12-10
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Validate deep cross-reference graphs without recursion

## Goal Capsule

Book Indexer accepts deep acyclic See references and reports the offending cycle in deep cyclic graphs. Use iterative depth-first traversal (KTD1). Deliver local commits and verification evidence for the orchestrator.

## Product Contract

The recursive call in `find_cycle` can exhaust Python's call stack before assembly can validate a deep See graph. The recursive implementation is present on `origin/main` at `66f50e4`.

- R1. Validate directed See graphs at depths beyond Python's recursion limit, including acyclic graphs with shared successors.
- R2. Visit starting nodes alphabetically and follow outgoing edges in their supplied order. Report the first cycle as a closed path beginning and ending at the back-edge target.
- R3. Preserve `validate_graph`'s signature, validation order, exception types, and diagnostic format.

## Planning Contract

- KTD1. Give each active DFS frame a node and a successor iterator. Resume the parent at its next edge when a child finishes. Use the existing visit states to distinguish active and finished nodes and reconstruct cycles from the active frames. Covers R1–R2.
- KTD2. Implement the change inside `find_cycle` so the public validator continues calling the same checks. Covers R3.

## Implementation Units

### U1. Replace recursive traversal and verify the public behavior

**Files**  `tests/unit/assembly/test_cross_refs.py` and `src/book_indexer/assembly/cross_refs.py`.

**Execution note**  Add tests first and verify that the two deep cases reproduce the recursion failure before applying KTD1 and KTD2.

**Test scenarios**

- Validate a chain deeper than Python's recursion limit and expect success.
- Add a back edge near the end of that chain. Expect `CycleDetectedError` with the exact closed cycle and no chain prefix.
- Validate a diamond graph whose branches converge on the same successor.
- Give a start node two cyclic branches in reverse alphabetical edge order and insert a separate, later alphabetical cycle first in the input. Expect the cycle reached through the first supplied edge.

## Verification Contract

Run the cross-reference selection and all documented pytest tests serially in chunks using the preinstalled environment. Reproduce any failures on the assigned base, run the documented lint and type checks where available, and record commands and results in the worker report.

## Definition of Done

Both deep regressions pass with iterative traversal, the ordering and convergence assertions pass, and the worker report identifies the commits and any remaining gates.
