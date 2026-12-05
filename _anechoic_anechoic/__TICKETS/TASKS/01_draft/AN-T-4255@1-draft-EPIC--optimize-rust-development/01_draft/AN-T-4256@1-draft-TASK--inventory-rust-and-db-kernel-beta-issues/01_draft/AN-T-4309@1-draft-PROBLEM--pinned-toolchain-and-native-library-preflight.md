---
atom_family: TKT
atom_id: AN-T-4309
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

Pinned toolchain and native library preflight

## Claim

### Prose Claim

The private owner used pinned Rust, DuckDB and DuckPGQ. Cargo and rustc remained unavailable here.

## Resolution criteria

Resolve Rust 1.100.1, required Cargo components, DuckDB 2.0.0, and the matching DuckPGQ binary for the actual host and target. Confirm from that same environment before admitting linked tests.

Establish the same executable and link identities on the host used for a new native claim.

## Evidence

Focused evidence available. [Pinned focused checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) cover packaging-source. Preflight tests refuse a mismatched DuckDB or DuckPGQ identity. In the native fixture, the pinned private binary and complete extension package served reads. No new Rust build ran. [Preflight tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-controls-r01/receipt.json) · [Native entry receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/entry-contract-r03.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference H04 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4735](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md), [AN-S-4737](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4737-QA-POLICY--verify-the-packaged-candidate-with-end-to-end-tests-and-a-canary.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C115 Rust build owner
