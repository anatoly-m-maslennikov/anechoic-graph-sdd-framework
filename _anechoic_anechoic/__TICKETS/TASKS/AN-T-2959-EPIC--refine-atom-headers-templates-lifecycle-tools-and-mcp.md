---
atom_family: TKT
atom_id: AN-T-2959
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-2959@3
state:
  status: active
  version: 4
  updated_at: '2026-12-01T17:46:04+00:00'
---


## Summary

Refine Atom Headers, Templates, Lifecycle Tools, and MCP

## Outcome

The authored Header defines each Atom. The compiled Model validates its Header and Template. Lifecycle tools and MCP use the same checks and derive file names and placement from the authored Atom.

## Delivery order

1. Finalize the common Header structure, field order, and Template rules
   for SPEC and TKT. Preserve the Task Template and its navigation labels.
2. Migrate the SPEC and TKT carriers to the agreed Header. Verify IDs,
   exact revision references, authored content, and derived placement.
3. Revise the backend lifecycle methods and MCP tools. Enforce the new
   SPEC Templates, create attached and detached Ticket Assets, and archive
   SPEC Drafts. Verify the packaged runtime and Workbench.

4. Replace full projection rebuilds after lifecycle writes with incremental
   refresh. Verify each transition and report its outcome and duration.
5. Read lifecycle schemas and rules from the pinned Project Model.
   Search for revisions in the configured filesystem or database
   mode. Allocate new Atom IDs from filenames under the write guard.
6. Bring the slowest supported single-Atom operation below 0.5 seconds.
   Reuse loaded lifecycle code and admitted Model and Structure rules.
   Apply only the carrier changes produced by the operation.

## Lifecycle transition coverage

Use AN-S-5256 and AN-S-5257 to enumerate the admitted direct and
containment transitions for SPEC and TKT. Verify PROJECT_CONFIG
separately through its registered routes. AN-T-4198 and AN-T-4199
track the current native lifecycle Model and Tool qualification.
Extend the host matrix from AN-T-2966 and the packaged MCP tests from
AN-T-2963. Cover creation, revision, publication, status change and
archive wherever declared. Mark declared transitions with no route as
coverage gaps. Test that refused transitions leave source and index unchanged.

Apply the carrier changes from each accepted transition to the affected
projection rows and relations, including removals and archived revisions.
Check the generation trace for each case to verify MCP sees the change
without a full projection rebuild.

Record family, Template, operation, source and target Status, expected and
actual outcome, pass or fail, and elapsed seconds for each case. Measure
from request submission until the expected result is visible through MCP.
Verify the exact revision and indexed Status for accepted transitions.
Report setup separately and attach the source revision and candidate image
ID. Use elapsed time to compare cases and expose regressions.

In the image phase, measure 50 sequential trials per single-Atom timing case,
from the MCP request to successful SQL readback on a ready runtime. Include
P10, P50, P90, and P95 in milliseconds per operation in the image test report.
Use the sample median for P50 and nearest rank for P10, P90, and P95.

Report the maximum across all trials. Count revision and archive carriers
of the same Atom ID together. Report timing for operations that change
multiple Atom IDs separately.

## References

AN-S-3160, AN-S-5255, AN-S-3176, AN-C-3193, AN-S-3196, AN-S-3199, AN-T-2932.
AN-T-4172 records the earlier lifecycle proposal. Follow AN-T-4173
for the current native lifecycle design.
