---
atom_family: TKT
atom_id: AN-T-4264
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

Archive read-cap and rollback replay

## Claim

### Prose Claim

N07 gives new historical-path evidence for bounded carrier reads.

## Resolution criteria

A fixture exceeds the old 8 MiB internal read bound. Bounded reads commit all intended scopes once. Force a failure and verify the original foreground and pending scopes survive.

Rebind cap and rollback coverage to the actual Archive owner.

## Evidence

Focused evidence available. The capture path identifies deferred Archive roots. This exercises the input boundary only. [Capture tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-controls-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P05 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md).

**Owner** C115 Archive owner
