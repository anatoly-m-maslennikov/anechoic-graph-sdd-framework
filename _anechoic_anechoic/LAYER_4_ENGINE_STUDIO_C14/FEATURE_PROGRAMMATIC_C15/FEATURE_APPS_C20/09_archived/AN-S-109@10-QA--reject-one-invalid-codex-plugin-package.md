---
atom_family: SPEC
atom_id: AN-S-109
container:
  component: C20
tier: 3
context:
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: 2026-10-24 02:14:24 +0400
---
## Summary

Reject one invalid Codex plugin package

# Reject one invalid Codex plugin package

## Claim checked

A Codex plugin package **contains** a coherent manifest, contained relative references, **and** matching marketplace entry.

## Test case

Build one package whose manifest names a missing packaged capability.

## Acceptance criteria

Package validation rejects it **before** marketplace publication **or** installation.

## Failure disposition

Stop packaging **and** report the missing **or** inconsistent carrier.
