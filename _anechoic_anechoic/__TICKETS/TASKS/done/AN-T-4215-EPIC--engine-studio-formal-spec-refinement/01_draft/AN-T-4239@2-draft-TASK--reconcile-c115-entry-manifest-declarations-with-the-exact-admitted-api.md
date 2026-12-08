---
atom_family: TKT
atom_id: AN-T-4239
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4239@1
state:
  status: draft
  version: 2
  updated_at: '2026-12-04T08:50:43.635668+00:00'
---
## Summary

Reconcile C115 Entry Manifest declarations with the exact admitted API

## Work

Reconcile AN-S-5259, AN-S-5260 and AN-S-5261 with the query-only DB Server decision and the Loader and Transformer split. C115 runs scoped read-only SQL and atomic SQL batches. C111 keeps its exact catalog reads and owns Atom lifecycle decisions. C45 coordinates operations, commits through C112 with its admitted credentials and serves Workbench through C116.

Declare Loader and Transformer as sibling Components. Loader captures and stages source facts with exact coverage. Transformer owns all database transformation rules, from staging through published projections and affected Result rematerialization. Extract its Python implementation from the accepted Current C59 projection and rebuild code at `34ff806b`. Reuse the SQL on the admitted query path and keep Model and Structure ownership with their current owners.

Use the formal ownership Draft and migration inventory in the AN-T-4215 worklog to reconcile all 47 previous C115 operations. Bind each transformation to the staged generation, exact Project, Runtime, Model and Structure, requested scope and committed publication basis. Verify that the basis still matches inside the transaction.

## Done when

The Component references the exact query-only entries and the Loader and Transformer contracts are declared. Prove parity with Current for capture coverage, Atom and Graph projections, audits and observations, affected Results, and public Workbench behavior. Preserve exact grants, transaction safeguards, Current default and all ordered AN-T-4190 gates. Complete native declaration admission under AN-T-4238 before activation.