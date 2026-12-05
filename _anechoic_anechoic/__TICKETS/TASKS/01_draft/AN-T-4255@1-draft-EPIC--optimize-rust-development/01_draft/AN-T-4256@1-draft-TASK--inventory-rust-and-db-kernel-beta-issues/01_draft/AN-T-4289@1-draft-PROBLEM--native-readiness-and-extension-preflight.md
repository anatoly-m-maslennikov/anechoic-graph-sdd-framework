---
atom_family: TKT
atom_id: AN-T-4289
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

Native readiness and extension preflight

## Claim

### Prose Claim

Native owner has a bounded process and extension receipt.

## Resolution criteria

Match the binary and extension identities, observe socket readiness from the expected process, and retain stderr and exit status. Repeated clean attempts execute the original cases and establish a disposition for any repeat failure.

Intermittent startup failure cause and disposition under the equivalent harness remain open.

## Evidence

Focused evidence available. The private positive fixture failed at extension_load when it lacked the DuckPGQ metadata sidecar. With the sidecar copied, readiness and scoped reads passed. The earlier intermittent cause remains open. [Extension-load failure](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/entry-contract-r02.stderr) · [Native entry receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/entry-contract-r03.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T03 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4735](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md), [AN-S-4737](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4737-QA-POLICY--verify-the-packaged-candidate-with-end-to-end-tests-and-a-canary.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C115 native test owner
