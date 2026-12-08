---
atom_family: SPEC
atom_id: AN-S-4715
container:
  component: C16
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 10
  updated_at: 2026-10-27 06:04:45 +0400
---
## Summary

Find Workflows and Actions by outcome

# Summary

Find Workflows and Actions by outcome

## Scope

the DISCOVER_OPERATIONS capability for Tool/DISCOVER_OPERATIONS.

## Claim

the DISCOVER_OPERATIONS Tool **must** return a ranked, bounded selection of active Workflow and Action definitions matching the requested outcome and filters.

## Details

- implement the methodology Action CA-O-113-PROJECT_CONFIGURATION-ACTION--find-workflows-and-actions-by-outcome.
- accept a query, Workflow or Action kind, Scope Unit and execution-kind filters, offset, and result limit; return summaries, definition bindings, and implementation availability.
- preserve the Operator's choice of what **to** execute; discovery, context retrieval, **and** observation provide capabilities.
- bounded **or** unavailable evidence **must** remain explicit **rather than** establish a successful assessment.
