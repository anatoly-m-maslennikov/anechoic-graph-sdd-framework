---
atom_family: TKT
atom_id: AN-T-4303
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

Faithful Darwin rollback observation

## Claim

### Prose Claim

Historical injection reached a different fault point.

## Resolution criteria

The intended native fault point is reached through the normal execution path. Capturing it does not change the query outcome. Verify rollback and cleanup at that point.

Repeat faithful fault observation through the accepted C115 publication path. Bind the original child and stage, prove owned spool release, confirm public readbacks, and observe the separately initiated successor.

## Evidence

Focused evidence available. The exact linked DuckDB library returned a native memory allocation error from a real CTAS under a 24 MB limit. An explicit ROLLBACK restored the old table and removed the transaction marker, including after reopen. This was a direct library fixture with no injected allocator or COMMIT error. C115 publication was outside the fixture. [Pinned Darwin CTAS fault](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/darwin-ctas-engine-r01/receipt.jsonl)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T17 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-5071](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-5305](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5305@1-draft-SWE-POLICY--record-c115-reader-settlement-and-delivery-independently.md).

**Owner** C115 native fixture owner
