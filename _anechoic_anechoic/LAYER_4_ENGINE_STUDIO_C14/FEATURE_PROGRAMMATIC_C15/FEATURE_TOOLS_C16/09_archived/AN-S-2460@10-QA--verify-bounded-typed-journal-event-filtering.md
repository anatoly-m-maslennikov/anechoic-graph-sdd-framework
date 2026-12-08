---
atom_family: SPEC
atom_id: AN-S-2460
container:
  component: C16
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: 2026-10-25 17:32:27 +0400
---
## Summary

Verify bounded typed Journal Event filtering

# Summary

Verify bounded typed Journal Event filtering

## Claim

The Tool applies CA-R-1850 unchanged to every valid canonical Event selector and rejects only unknown or ambiguous Event selectors at its local boundary.

## Test case

Query a fixed snapshot containing scalar, null, array, object, nested,
escaped-key, and array-index values through shared valid/invalid fixtures, plus
unknown, bad-pointer, and dot-qualified Event selectors.

The fixed snapshot includes one Event with `optional: null` and one Event
without `optional`: the valid selector `event:/optional` compared with `null`
matches only the explicit-null Event, while the missing-field comparison is
false under CA-R-1850.

## Acceptance criteria

Shared valid and invalid cases preserve CA-R-1850 results for every Event value
type, including the explicit missing-versus-null fixture; local invalid
selectors return invalid-filter diagnostics and no fallback.
Request-byte, depth, token, IN-member, page-size, selected-field, timeout, and
retained-finding maxima each reject at maximum plus one (or time out) and expose
configured and consumed budget evidence.

## Failure disposition

Reject a divergent local grammar, selector fallback, or filename-based value.
