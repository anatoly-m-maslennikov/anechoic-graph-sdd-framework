---
atom_family: SPEC
atom_id: AN-S-1271
container:
  component: C15
tier: 3
context:
  viewpoint: QA
state:
  status: archived
  version: 13
  updated_at: 2026-10-22 12:45:09 +0400
---
## Summary

Reject file mutation with unmet precondition

# Reject file mutation with unmet precondition

## Claim checked

one PROGRAMMATIC file mutation stops **before** writing, replacing, **or** removing a
file **when** its declared target **or** precondition is invalid.

## Applicable conditions

apply **when** a component writes, replaces, **or** removes a file.

## Test case

request one file mutation with a declared precondition that does **not** hold.

## Acceptance criteria

pass **only** **when** the operation returns the precondition failure **and** leaves the
target bytes unchanged.

## Failure disposition

reject the mutation **and** preserve the existing target for diagnosis.

## Sources

- [CA-M-409 — Bound file and subprocess effects](../05_method/CA-M-409-PROGRAMMATIC-STANDARD-IMPLEMENTATION_METHOD--bound-file-and-subprocess-effects.md)
