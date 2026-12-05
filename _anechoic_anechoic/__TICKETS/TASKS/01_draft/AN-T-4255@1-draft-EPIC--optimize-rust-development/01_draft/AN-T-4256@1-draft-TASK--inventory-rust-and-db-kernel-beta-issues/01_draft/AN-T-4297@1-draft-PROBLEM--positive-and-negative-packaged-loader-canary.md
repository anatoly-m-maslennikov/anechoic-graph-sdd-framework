---
atom_family: TKT
atom_id: AN-T-4297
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

Positive and negative packaged loader canary

## Claim

### Prose Claim

Historical packaged loader canary and mock repair.

## Resolution criteria

A real Rust execution emits its loader marker and proves database reuse. A missing marker fails the canary. All mocked browser requests are answered by the mock.

Require the marker and same-image reuse on the next delivery candidate.

## Evidence

Focused evidence available. Canary evidence tests require a Rust loader, the matching watcher marker and valid PID, and database reuse. They refuse a Python loader, missing watcher observation and an incorrect reuse claim. Logs are mocked. [Canary evidence tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/canary-evidence-r01/receipt.json) The historical packaged smoke observed Rust and Dev E2E database reuse. The earlier canary caught the missing marker in the log mock. The test-only fix supplied the marker and asserted the exact log invocation. The archive does not verify browser mock completeness or reuse on the next candidate. [Historical packaged loader receipts](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/loader-release-audit-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T11 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4735](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md), [AN-S-4737](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4737-QA-POLICY--verify-the-packaged-candidate-with-end-to-end-tests-and-a-canary.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C30 loader owner with Delivery
