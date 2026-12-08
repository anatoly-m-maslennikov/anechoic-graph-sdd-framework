---
atom_family: SPEC
atom_id: AN-S-2362
container:
  component: C16
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 7
  updated_at: 2026-10-26 05:59:45 +0400
---
## Summary

Preserve Journal query read-only and secret boundaries

# Summary

Preserve Journal query read-only and secret boundaries

## Scope

The query authorization boundary.

## Claim

FIND_AND_FETCH_JOURNAL_EVENTS **must not** create mutation authority, read credentials or secrets, or evaluate arbitrary SQL or code.

## Details

Rejected inputs and redacted protected values are reported as boundaries, not fetched, logged, or transformed into authority.
