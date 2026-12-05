---
atom_family: TKT
atom_id: AN-T-4308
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

Authorized host and sandbox capability preflight

## Claim

### Prose Claim

Source-level checks ran here; separate owner-run native controls are scoped to their host.

## Resolution criteria

Prove required browser launch, watcher registration, and owner-bound process and group inspection in the intended environment before running the expensive check. Report a prerequisite failure explicitly.

Prove browser, watcher, and owner-group capabilities for every actual qualification environment.

## Evidence

Focused evidence available. Browser preflight unit tests validate timeout and prerequisite refusal with mocked process calls. The isolated C115 process group actually settled. Browser launch and watcher admission are still required on target environments. [Preflight tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-controls-r01/receipt.json) · [Native entry receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/entry-contract-r03.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference H03 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4738](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4738-QA-POLICY--measure-performance-and-load-on-the-production-candidate.md), [AN-S-5071](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md).

**Owner** Host operator with the affected harness owner
