---
atom_family: SPEC
atom_id: AN-S-5304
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

Preserve C115 wire values and terminal outcomes

## Semantics

Applies to the C115 DB Kernel beta implementation. C115 with C45/C116/C117 at the public boundary owns the scoped integration.

## Claim

### Prose Claim

Preserve supported type metadata, ordered values, NULL and explicit terminal errors. One invocation evaluates the admitted SQL once.

## Verification

The opt-in check requires exact policy and Problem binding. Use statement admission and matched wire fixtures for ordered values and terminal behavior. Static checks cannot establish those runtime outcomes.

## Sources

[AN-S-4803](../../../01_TIER_1_ARCHITECTURE/AN-S-4803-PUBLIC_API-POLICY--report-studio-http-status-by-request-outcome.md), [AN-S-5072](../../AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md). Inventory provenance [AN-T-4256](../../../../__TICKETS/TASKS/01_draft/AN-T-4255@1-draft-EPIC--optimize-rust-development/01_draft/AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).
