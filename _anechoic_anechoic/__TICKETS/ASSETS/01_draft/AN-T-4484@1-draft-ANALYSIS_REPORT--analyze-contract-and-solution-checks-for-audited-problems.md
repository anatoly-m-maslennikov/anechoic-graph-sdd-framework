---
atom_family: TKT
atom_id: AN-T-4484
container:
  component: C00
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T14:30:12.462802+00:00'
---

## Summary

Analyze Contract and Solution checks for audited Problems

## Scope

This report is the AN0 authority review packet for AN-T-4480 and
AN-T-4482 under AN-T-4321. AN-T-4476 maps the individual audit
Problems. AN4 owns checker execution and generated or replayed cases.

## Existing authority

A Component Manifest declares boundaries. Its embedded Contract
owns observable outcomes. Its Solution owns internal transitions and
required effects. C75 resolves exact carrier pins and compares the
normalized claims. C92 generates cases where the claims express an
input and an independent expected result.

## Findings and required declarations

| Problems | Owning claim to review | Verification |
| --- | --- | --- |
| AN-T-4387–4390, 4439, 4470, 4472 | DB Server effects and query-history ownership. State allowed SQL across admitted databases, query completion independent of auxiliary history, one history row per Run, and restart guarantees. | Use admitted write and denied cases, empty deferred metadata, a held history lock, two databases, and restart. Count history separately from dispatch. Keep Result lifecycle outside the DB Server grant. |
| AN-T-4396, 4398–4400, 4437, 4438, 4452 | Lifecycle Contract and Solution. Declare copy identity, valid Container and template, changes permitted on a no-op, supported Draft edits, and the read scope of a single-Atom action. | Generate lifecycle state cases. Run the historical copy, invalid Container, stale browser refusal, and unrelated-ingestion-error workloads. Set latency budgets only from an admitted profile. |
| AN-T-4402–4407, 4427, 4440–4443, 4445, 4458, 4460 | Workbench and backend route Contracts. Define offered modes, request and Project identity, response framing, dependency order, and the delivery required on each successful terminal branch. | Check every reachable success exit. Remove delivery facts from one path without changing its result. Run the real request and cancellation fixtures. Current streaming was deferred. |
| AN-T-4391, 4395, 4411, 4432–4436, 4450, 4457 | Source reader and ingest Contracts. Define typed carrier admission, path ownership, symlinks, watcher-loss outcome, error retention, and continued valid queries for a rejected carrier. | Test Rust and Python against independent expectations. Replay overflow, replacement, malformed YAML, dangling references, and read errors with a retained parse issue. |
| AN-T-4408–4409, 4428, 4430, 4444, 4446, 4448–4449, 4451 | Model and Project publication Solutions. Declare complete input fingerprints and page scope, receipt identity, one visible generation, and the previous state and diagnostic on failure. | Run large staging, exact receipt binding, compiler change, bad prebuilt Model, successful publish, and injected late failure. Native transaction abort is allowed. An attempted build failure ends the invocation. |
| AN-T-4393, 4394, 4401, 4404, 4410, 4412, 4413 | Entry-point Contracts and Solutions. Specify a failure outcome and one event on the shared diagnostic sink for each invocation. | Inject each entry-point failure. Read the actual response, exit code, and diagnostic before evaluating conformance. Reuse SWE Policies AN-S-5071 and AN-S-5072. |
| AN-T-4414, 4415, 4418, 4423–4425, 4453–4456, 4468–4469 | Local Release and package operating claims. Specify the requested target, relevant build inputs, supported gate and continuation, selected health probe, and approved resource envelope. | Build or exercise a disposable candidate. Compare the exact requested and observed Project, port, image, and probe. Interpret AN-T-4415 under the approved version rule. |
| AN-T-4473 | Put the allocation guarantee in the owning executable Solution. Retain the externally visible promise in the owning Contract where it applies. | Trace a bound implementation allocation and a conflicting allocation. A prose-only claim lacks executable coverage. |

## Acceptance

Identify exact Manifest and Solution pins and which expected observations
are already declared. Give AN4 the unresolved formal fields, cases, and
observable entry points. The first checker case is C116 terminal delivery.
The first Model-dependent runtime case is an undeclared Relation with a
retained ingestion issue and a working Project query.
