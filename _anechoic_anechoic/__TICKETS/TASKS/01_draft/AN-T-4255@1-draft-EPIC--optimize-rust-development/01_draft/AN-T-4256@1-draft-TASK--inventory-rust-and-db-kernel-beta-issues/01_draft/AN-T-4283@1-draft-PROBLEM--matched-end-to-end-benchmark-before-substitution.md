---
atom_family: TKT
atom_id: AN-T-4283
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

Matched end-to-end benchmark before substitution

## Claim

### Prose Claim

Historical matched benchmark justified keeping Python on that path.

## Resolution criteria

Compare baseline and candidate on identical fixtures, caches, and cold Workbench readiness endpoints. Verify output parity and agreed wall-time and memory thresholds before changing the parser.

Remeasure only if the parser substitution returns for review. Capture both raw arms, fixture identity, input parity and cache state.

## Evidence

Earlier evidence or open proof. The private evidence check rejected the staged-versus-admitted comparison, kept the historical decision intact, and identified missing cache, fixture and resource evidence for the loader comparison. Six independent calibration faults were refused. [Applied benchmark evidence check](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/p24-adoption-evidence-r01/receipt.json) The historical AN-T-4151 Dev E2E cold fixture and the packaged reuse smoke exercised different startup paths. Neither supplies a same-image packaged cold comparison for the parser substitution. [Historical packaged loader receipts](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/loader-release-audit-r01/receipt.json) The exact AN-T-4099 carrier records the decision to keep the Python parser on the tested path. The prototype added 14.77 s to full capture and 21.29 MiB to peak memory despite reducing YAML-check CPU. The later Rust loader startup comparison tested a separate path. Its archived comparator output confirms equal cold first-SQL projections with 56,214 rows and 114,486 admitted edges. Filesystem cache state was not independently established. [Historical parser decision audit](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/parser-decision-audit-r01/receipt.json) · [Archived cold comparison](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/loader-comparison-archive-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P24 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4738](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4738-QA-POLICY--measure-performance-and-load-on-the-production-candidate.md), [AN-S-5071](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md).

**Owner** C30 parser owner
