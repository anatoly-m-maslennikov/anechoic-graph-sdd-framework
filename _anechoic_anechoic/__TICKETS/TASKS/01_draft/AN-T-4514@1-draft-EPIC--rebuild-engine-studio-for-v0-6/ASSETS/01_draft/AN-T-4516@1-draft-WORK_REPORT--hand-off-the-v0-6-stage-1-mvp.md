---
atom_family: TKT
atom_id: AN-T-4516
container:
  atom: AN-T-4514
priority: 2
context:
  template: work_report
relations:
  is_work_report_for:
    - AN-T-4514
state:
  status: draft
  version: 1
  updated_at: '2026-12-21T07:30:55Z'
---

## Summary

Hand off the v0.6 Stage 1 MVP

## Details

### Implementation baseline

Start from local `amm/dev` at formal verification baseline `9c8009e04490200e7c02755e152af28c6b235a1e`.
Use the default Active Programmatic Beta selection. It contains 37 callable
Endpoints and the bootstrap Seed. The
[Epic](../../../AN-T-4514@1-draft-EPIC--rebuild-engine-studio-for-v0-6.md) owns the MVP scope and Definition of Done.

C211 uses one narrow Loader. Reuse compatible C30 parser and watcher
pieces and the C59 path-delta pattern. C211 receives the shared watcher
and stages through the DB Adapter. Run the shared fixtures on this one
implementation.

### Implementation order

1. **C202, C209, C210, C201 and C204.** Bind the Rust DB Server, shared
   DB and File Adapters, Project startup, and the owner catalog. Verify
   create, open, both logical access modes, and native transaction
   settlement on the linked DuckDB build.
2. **C203, C211 and C217.** After bootstrap, capture one complete staging
   generation. Publish the Model-shaped Atom and Relation rows on the
   same Project database. Confirm readiness from the matching projection
   commit. Compare the SQL output and diagnostics with the compiled Model.
3. **C213, C214 and C215.** Bind the three builders in order and record their
   publication receipts and applied formal-section hashes. Route Formal
   Endpoints changes through C214. Verify the active C203 carrier's
   specialized Solution through C215 when the implementation is bound.
4. **C218, C206 and C207.** Wire the two Atom Revision Lifecycle Tools
   through Backend and MCP. Confirm the two-tool catalog and saved file
   and database readback. Create or edit returns the saved source. Change
   Status returns the saved Ref ID. A promotion that assigns a fresh Atom
   ID starts at version 1.

### Verification already available

- The full Active Lean suite passed at this baseline. C203's authored
  Access and both Contracts now use the same section parser as C215.
  The exact C203 sections passed. The controls reject an extra Access
  definition, a missing Endpoint definition, and a `set_option` command.
  [Lean log](stage-1-evidence/active-lean.txt)
- The prior Foundation run at `a338280e87f6267f80b9e99fce053c2e321d8b0e`
  passed 15 DuckDB projection cases.
  Both lifecycle reply shapes matched. The comparison recorded a
  legacy-to-typed C213 reply difference, so use the typed Active C213
  Contract as authority. [Foundation receipt](stage-1-evidence/foundation.json)
- Local C215 and C216 controls passed for Solution graphs, calls,
  dependencies and source bindings. Access and binding evidence leaves
  returned values and effects unverified until a proof or execution covers
  them. [Local conformance log](stage-1-evidence/local-conformance.txt)

Use [the Active Lean verifier](../../../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/programmatic-beta-endpoints/verify.sh),
[Foundation verification](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/verify_foundation.py), and
[the local conformance controls](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/verify_local_checks.py).
The linked evidence is copied from the review runs. The Lean log replaces
host-specific path prefixes with `<repo>` and `<temp>`. These are baseline
results, not acceptance evidence for the delivered implementation.

### Evidence required to close Stage 1

Run one disposable Project through startup, Model → Structure → Formal
Spec publication, incremental edits, and both lifecycle tool routes.
Use the Epic's deterministic two-edit test: pause the admitted Model
build, wait for both staging commits, then release it. Prove from receipts
that the original chain used its pinned inputs and exactly one follow-up
used the newest generation. Read back files and committed database rows.
Record the exact Model, Structure, Formal Spec, code bindings, and receipts
against the Epic's Definition of Done.

Keep generated property-based and model-based tests, broad source-to-Lean
checks, and the review of extra behavior on the bound implementation in
the Stage 1 verification scope. Record unsupported claims as unverified.
The shared section, per-Declaration, and whole-inventory reporting
proposal remains in the formal review. Extended failure evidence stays in
[AN-T-4515](../../../../../ISSUES/01_draft/AN-T-4515@1-draft-PROBLEM--stage-1-formal-spec-checks-miss-required-evidence.md).

[AN-T-4517 · Stage 2](../../../AN-T-4517@1-draft-EPIC--deliver-the-v0-6-stage-2-realization-graph.md) owns the Implementation Loader,
SQL-queryable Realization Graph, and DuckPGQ.
[AN-T-4518 · Stage 3](../../../AN-T-4518@1-draft-EPIC--deliver-the-v0-6-stage-3-studio-tools-and-console.md) owns IWE Console, automatic
conformance publication, and the Component and Spec Bind editing tools.
