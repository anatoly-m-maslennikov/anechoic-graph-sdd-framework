---
atom_family: TKT
atom_id: AN-T-4298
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

Packaging inputs comparison and Docker-free source test

## Claim

### Prose Claim

The ordinary private image built and passed bounded Selected Example.

## Resolution criteria

Both image paths select all required C115 inputs and the intended DuckDB library. Source-only tests never reach Docker cleanup. The intended image passes the Selected smoke check.

Maintain C81/Studio input parity and the exact ordinary route when packaging changes.

## Evidence

Focused evidence available. [Pinned focused checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) cover packaging-source.

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T12 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4735](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md), [AN-S-4737](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4737-QA-POLICY--verify-the-packaged-candidate-with-end-to-end-tests-and-a-canary.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C81 and Studio packaging owners

## Current verification

The final `e292617c` Linux image is bound to its build context. C81 and Studio selected the same 16 C115 paths, bytes and modes. The ordinary Selected Run and Page used this image. [Matched Selected and Current receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/retained-route-e29261-paired.json) · [Image custody](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/c115-image-e29261-custody.json)
