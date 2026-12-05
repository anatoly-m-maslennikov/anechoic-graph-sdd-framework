---
atom_family: TKT
atom_id: AN-T-4284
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

Retained projection reuse after coverage loss

## Claim

### Prose Claim

Historical host and C63 watcher reuse control.

## Resolution criteria

Confirm unchanged Structure reuses the projection after coverage loss. A changed Structure still rebuilds and passes the same packaged canary.

Verify the exact successor if Structure recovery changes.

## Evidence

Focused evidence available. [Pinned focused checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) cover publication-and-continuity. Current-pin mocked evidence accepts a retained restart and rejects a cold restart claim. It also detects drift in the retained database fingerprint. The actual package and watcher recovery remain separate. [Canary evidence tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/canary-evidence-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P25 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md).

**Owner** Current Rust watcher integration owner
