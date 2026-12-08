---
atom_family: SPEC
atom_id: AN-S-3887
container:
  component: C21
tier: 3
context:
  viewpoint: QA
state:
  status: archived
  version: 14
  updated_at: 2026-10-26 00:46:35 +0400
---
## Summary

Reject one incompatible MCP protocol initialization

# Reject one incompatible MCP protocol initialization

## Claim checked

MCP initialization admits **only** a declared compatible protocol revision **and** capability set.

## Test case

Initialize with one unsupported required protocol capability.

## Acceptance criteria

Initialization fails with a machine-readable incompatibility diagnostic **and** no undefined compatibility mode.

## Failure disposition

Stop the session **before** registry use **or** Tool dispatch.
