---
atom_family: TKT
atom_id: AN-T-4295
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

C61 dependency and linker preflight

## Claim

### Prose Claim

Historical C61 rebuilt parity and link evidence.

## Resolution criteria

Resolve the correct frontend dependencies, executable, DuckDB library and architecture before collection. The expected six Rust cases run without skips. Report debug-strip warnings separately from link failure.

Verify the selected C61 helper and frontend dependencies on changed input pins.

## Evidence

Focused evidence available. Frontend preflight refuses missing or non-lockfile versions before the mocked command, and checks offline arguments. This did not link C61 or run its six Rust cases. [Preflight tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-controls-r01/receipt.json) Archived exact-pin C61 built with the debug-strip warning and passed the provisioned digest and parity suite. The current integrated crate tree is byte-identical. The first web-scanner failure came from a missing Lean executable, and the original binary path is now absent. [C61 archived execution and crate custody](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c61-binary-custody-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T09 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C61 Rust build owner
