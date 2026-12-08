---
atom_family: SPEC
atom_id: AN-S-2456
container:
  component: C16
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: 2026-10-24 11:58:20 +0400
---
## Summary

Verify selected Run source admission and currentness

# Summary

Verify selected Run source admission and currentness

## Scope

The shared RUN_SUPPORT admission boundary for selected operation routes and
their current Operator authorization.

## Claim

RUN_SUPPORT starts only an explicitly selected, current, Operator-authorized
selected Run in its sealed Initiative context.

## Test case

Exercise a golden read-only preview for one selected route with typed
parameters, target frontier, requested effects, a declared current
selected-source binding, and the complete definition-manifest reference/digest.
Then execute it with a freshly issued authorization bound to that exact preview
receipt, request ID, and all four digests. Exercise optional exact expected
definition revisions, an unselected Tool-shaped request, a missing proposal
receipt, an alias mode, and a repeated request ID with changed canonical input.
Between preview and execute, independently change each source registry/binding,
definition manifest, target frontier, effects digest, and authorization
freshness evidence.

## Acceptance criteria

- Default preview is read-only and returns one sealed proposal receipt with the
  request ID plus route, source-freshness, parameters, target-frontier, effects,
  and definition-manifest digests. It has no actual Run ID or Event identity.
- Only literal `execute` with the matching current proposal receipt and
  authorization creates the actual Run IDs and its `Started` evidence with the
  supplied Initiative and admitted bindings. The fixture asserts the returned
  actual IDs, not merely requested IDs.
- Missing, altered, unselected, stale, alias-mode, or request-ID-conflicting
  inputs return stable non-start results with no fabricated execution record or
  effect. A changed source/context blocks dispatch for revalidation, preserves
  prior bindings, and neither substitutes a newer Version nor reuses approval.

## Details

The fixture records the exact selected-source registry and selected-binding
references/versions/digests, complete manifest reference/digest, sealed preview
receipt, authorization bindings, and currentness comparisons. It does not
substitute a mocked route for the admitted route contract. The checked assertion
is the Claim above.

## Failure disposition

Reject an implementation that infers a route, creates a Run/Event for preview,
auto-starts from observation, loses Initiative context, accepts non-`execute`
mutation, or starts after any exact currentness/authorization comparison fails.
