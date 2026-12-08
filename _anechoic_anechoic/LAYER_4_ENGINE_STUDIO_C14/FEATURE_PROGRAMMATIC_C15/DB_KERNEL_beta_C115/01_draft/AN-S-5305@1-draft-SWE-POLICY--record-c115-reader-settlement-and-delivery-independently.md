---
atom_family: SPEC
atom_id: AN-S-5305
container:
  component: C115
tier: 0
context:
  template: POLICY
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T18:03:56.567933+00:00'
---
## Summary

Record C115 reader settlement and delivery independently

## Semantics

Applies to the C115 DB Kernel beta implementation. C115 read transaction and C45 generation owner owns the scoped integration.

## Claim

### Prose Claim

Finish or roll back the owned read before reporting transaction settlement. Preserve unknown delivery, explicit errors, and separate saved-definition and history authority.

## Verification

The opt-in check verifies that the read path checks rollback and that the settlement diagnostic follows reader-lock release. Test disconnection, rollback, and saved-definition lifetime at their actual runtime boundaries.

## Sources

[AN-S-5071](../../AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md), [AN-S-5072](../../AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-4736](../../../01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md). Inventory provenance [AN-T-4256](../../../../__TICKETS/TASKS/01_draft/AN-T-4255@1-draft-EPIC--optimize-rust-development/01_draft/AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).
