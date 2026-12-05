---
atom_family: TKT
atom_id: AN-T-4290
container:
  atom: AN-T-4256
priority: 2
context:
  template: problem
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T18:03:56.567933+00:00'
---
## Summary

Rollback harness self-check and native fault control

## Claim

### Prose Claim

Historical rollback fixture repair and focused native poison/rollback evidence.

## Resolution criteria

Prove the fixture distinguishes internal schemas from application schemas, reaches the intended injection, and observes expected effects before, during, and after rollback.

Reach the intended fault point under the final route; use T17 for CTAS.

## Evidence

Focused evidence available. [Pinned focused checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) cover publication-and-continuity.

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T04 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-5071](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-5305](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5305@1-draft-SWE-POLICY--record-c115-reader-settlement-and-delivery-independently.md).

**Owner** C115 rebuild test owner
