---
atom_family: TKT
atom_id: AN-T-4475
container:
  component: C00
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
---

## Summary

Audit two weeks of ANECHOIC sessions for bugs and scope drift

## Scope

The review window runs from 2026-11-24 13:31:59 UTC through 2026-12-08 13:31:59 UTC. The script collected 94 BB logs, including archived and delegated sessions. Two native Codex histories matched BB transcripts. The remaining native history with this working directory was unrelated.

The script located 735 candidates, including 18 standalone “what” replies and removal language. Luna retained 255 leads after triage. Terra used exchanges, file diffs, receipts, and test output to verify the actionable cases. Unproven causes and routine design changes remain audit leads.

## Test evidence

The search found 69 saved reports with failure indicators. The reviewers used the exact failed cases and later evidence to separate expected failures, environment failures, and product or test defects. Four targeted tests failed again on `amm/dev` at `d130695257`.

The failing cases were C115 obsolete Spec wording, cancellation before child dispatch, Selected-host fixture imports, and the lifecycle route grid’s unittest-only result access. Other cases use historical evidence.

## Registration

Filed 89 distinct Problems. 41 are Active and 48 record corrected historical cases. Resolved refers to the cited correction in its verified scope. An Active historical case retains its original evidence and needs a current equivalent replay when the target status is unknown.

The review matched the archive timeout to AN-T-3983 and the prior formal counterexamples to AN-T-3948 through AN-T-3964.

## Problem index

### Active

- AN-T-4386 · C14 · C115 Darwin startup failed before dispatch on a QueryLog lock conflict
- AN-T-4387 · C14 · C115 isolation test expects obsolete Draft wording
- AN-T-4388 · C14 · One public Run produced three QueryLog records
- AN-T-4389 · C14 · Empty deferred array metadata differs across Current and C115
- AN-T-4390 · C14 · Query-history lock delayed C115 completion after the row was delivered
- AN-T-4391 · C14 · Backend API tests failed during Kernel startup
- AN-T-4392 · C14 · Selected host test fails under the recorded import mode
- AN-T-4393 · C21 · Docker startup uses a local error handler instead of the shared decorator
- AN-T-4394 · C21 · MCP startup entry points use a local error wrapper
- AN-T-4395 · C30 · Manifest reader rejected documented sections
- AN-T-4396 · C35 · Spec copy can archive the source revision
- AN-T-4397 · C35 · Route matrix fails under pytest
- AN-T-4398 · C35 · Production single-Atom actions took minutes
- AN-T-4399 · C35 · Broader lifecycle test failed on Ticket promotion
- AN-T-4400 · C35 · Unchanged Draft submission refreshed Updated At
- AN-T-4401 · C37 · Entity Graph renderer reports one failure twice
- AN-T-4402 · C43 · Workbench cancellation test never reaches child dispatch
- AN-T-4403 · C43 · Current streaming route returns workbench_unavailable
- AN-T-4404 · C43 · Workbench event relay emits failures outside the shared decorator
- AN-T-4405 · C43 · Two-worker Workbench run times out
- AN-T-4406 · C46 · Save View times out after pending view update
- AN-T-4407 · C46 · Grid request exceeds five-second deadline
- AN-T-4408 · C50 · Formal Model generator still pins a stale Structure effect
- AN-T-4409 · C59 · Lifecycle still read the prior Model after rebuild publication
- AN-T-4410 · C59 · Kernel SQL read handler emits failures outside the shared decorator
- AN-T-4411 · C59 · An undeclared Relation stopped Kernel startup
- AN-T-4412 · C59 · Kernel SQL write handler emits failures outside the shared decorator
- AN-T-4413 · C62 · Manifest watcher emits failures outside the shared decorator
- AN-T-4414 · C63 · Failed Local Release startup probes were unavailable after cleanup
- AN-T-4415 · C63 · Release allocated a version below the deployed version
- AN-T-4416 · C75 · Lean verifier rejects computed Property names
- AN-T-4417 · C75 · Shared Lean validators rejected required sections on six real carriers
- AN-T-4418 · C81 · Frozen C115 publication exceeds the release temporary filesystem
- AN-T-4419 · C96 · Static gate failed on unclassified dictionary candidates
- AN-T-4420 · C96 · Event scanner reports a false cutoff after method rebinding
- AN-T-4421 · C96 · Enabled source-size policy skipped the module size limit
- AN-T-4422 · C00 · Team Lead continued routine status relays after a stop instruction
- AN-T-4423 · C00 · Qualification stopped on a 0.4-second telemetry deadline
- AN-T-4424 · C63 · Local Release required repeated ad hoc scripts
- AN-T-4425 · C63 · Static reported missing ec only after running the suite
- AN-T-4426 · C14 · Spec work changed source in the wrong worktree

### Resolved

- AN-T-4427 · C116 · Public Run returns NDJSON to a JSON caller
- AN-T-4428 · C14 · Full-project Archive projection refresh exceeds result cap
- AN-T-4429 · C14 · Foreign Project status transitions fail authority admission
- AN-T-4430 · C14 · A 64 MiB transport ceiling stopped full Model generation
- AN-T-4431 · C21 · C21 qualification cited an obsolete admission pin
- AN-T-4432 · C30 · Rust loader admitted conflicting control-root evidence
- AN-T-4433 · C30 · Rust watcher could lose Linux coverage
- AN-T-4434 · C30 · Rust staging retained a stale directory inventory
- AN-T-4435 · C30 · Rust staging treated symlinks inconsistently
- AN-T-4436 · C30 · Rust accepted malformed headers or changed YAML interpretation
- AN-T-4437 · C35 · Draft tool admitted a retired Component Contract template
- AN-T-4438 · C35 · Draft creation failed after a full Project scan
- AN-T-4439 · C43 · C117 query history did not survive the selected restart path
- AN-T-4440 · C43 · REST Tool catalog admitted malformed entries
- AN-T-4441 · C43 · REST routing expanded a Tool request beyond its contract
- AN-T-4442 · C43 · REST response accepted a mismatched Project receipt
- AN-T-4443 · C43 · REST catalog and governing Spec drifted
- AN-T-4444 · C45 · C59 Status authority invalidates a valid publication receipt
- AN-T-4445 · C45 · Relay test callback signature fixed
- AN-T-4446 · C50 · Compiled Model reuse ignored compiler changes
- AN-T-4447 · C50 · A child default could override an inherited fixed Model value
- AN-T-4448 · C50 · Incompatible prebuilt Model could block startup
- AN-T-4449 · C50 · Startup timing hid structured Model diagnostics
- AN-T-4450 · C59 · Atom read failure can clear an older parse issue
- AN-T-4451 · C59 · Late Model rebuild failure left no runtime diagnostic
- AN-T-4452 · C63 · Console browser gate waited for obsolete behavior
- AN-T-4453 · C63 · A .DS_Store change stopped an image rebuild
- AN-T-4454 · C63 · Packaged canary missed the production Docker health failure
- AN-T-4455 · C63 · Stopped container made Local Release port ownership ambiguous
- AN-T-4456 · C63 · Candidate used a shorter startup deadline than production
- AN-T-4457 · C65 · Strict settings migration changed invalid logging input behavior
- AN-T-4458 · C74 · Boundary reader used the obsolete nested Tool API path
- AN-T-4459 · C75 · Live Model fixtures broke two schema tests
- AN-T-4460 · C75 · Tool API verifier missed delivery on an unlabeled success branch
- AN-T-4461 · C75 · Active Model Lean check exceeded 120 seconds
- AN-T-4462 · C96 · Offline receipt checker accepted matching but incorrect Result values
- AN-T-4463 · C96 · Offline rebuild checker accepted a baseline read after dispatch
- AN-T-4464 · C96 · Offline receipt checker accepted an unrelated HTTP error
- AN-T-4465 · C96 · Offline receipt checker accepted the wrong Project route
- AN-T-4466 · C00 · Token savings were attributed to import cleanup without a matched task
- AN-T-4467 · C43 · A qualification receipt cited the wrong concurrent Workbench test
- AN-T-4468 · C63 · Ignored build output blocks C63 input gate
- AN-T-4469 · C63 · Local Release qualified an isolated port instead of the requested Project
- AN-T-4470 · C14 · DB Server work expanded into Result lifecycle after a query-only direction
- AN-T-4471 · C14 · Engine Runtime Draft contained rejected reference footer
- AN-T-4472 · C14 · MVP Spec added an unrequested single-database restriction
- AN-T-4473 · C16 · Allocation guarantee was written to prose instead of the formal Solution
- AN-T-4474 · C75 · Fixed seed contradicted fresh-random request
