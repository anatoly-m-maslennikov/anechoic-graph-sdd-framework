---
atom_family: SPEC
atom_id: AN-S-5306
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

Verify C115 Rust source with pinned tools and exact checks

## Semantics

Applies to the C115 DB Kernel beta implementation. C115 Rust crate owner owns the scoped integration.

## Claim

### Prose Claim

Pin the toolchain and dependency lockfile. Require named formatting, compiler, lint and linked checks to report their actual verdict and skips.

## Verification

The opt-in check verifies the pinned Rust toolchain, edition and matching crate lock entry. Preserve the exact crate-local formatter, compiler, Clippy and linked test verdicts.

## Sources

[AN-S-4739](../../../01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md), [AN-S-4735](../../../01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md). Inventory provenance [AN-T-4256](../../../../__TICKETS/TASKS/01_draft/AN-T-4255@1-draft-EPIC--optimize-rust-development/01_draft/AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).
