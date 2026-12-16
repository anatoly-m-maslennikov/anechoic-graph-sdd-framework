---
atom_family: TKT
atom_id: AN-T-4321
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T12:55:49.722940+00:00'
---

## Summary

Lean Spec and Realization validation

## Objective

Check Programmatic Beta against its declared Access, Contracts, and Solutions. Reuse Spec Bind, the Realization Graph, and the existing test suites.

Pilot the shared Policy Library on the C213 Model Compiler first, then apply it to Atom Revision Lifecycle Tools (Beta C218). Compare the Current C111 realization where it is bound. Keep the C201 startup qualification in scope.

## Build order

Build the formal libraries top-down. Start with the ANECHOIC Model, then the Project Model and Project Structure. Build the Formal Specs on that foundation. Declare Access and Endpoint Contracts first, then Solutions. Each library imports the declarations it needs from its predecessors.

Build Realization validation bottom-up. Start with one real entry point and capture its calls, state changes, and effects. Bind that evidence to the exact formal claims and check it against the libraries. Expand coverage from the first slice.

## Verify the Model and Structure foundation

1. Build and publish the Project Model from active Model Manifests.
   Use the prebuilt Anechoic Canonical Model for admission. Publish
   the compiled Model and resolved Templates through the existing
   Project DB schema.
2. Build and publish the Project Structure from active Component and
   Endpoint Identity declarations. Validate it against the published
   Project Model. Keep Boundaries, Contracts, and Solutions out of
   the Structure input.
3. Read the published Project Model and Structure as the foundation of
   the Formal Spec Engine. Validate Endpoint Access, Contracts, and
   Behavior Traits first. Then check Solutions against those accepted
   Contracts. Verify the implementation against those Specifications
   after both checks pass.
   Compare each proposed Contract with the Canon Processor's resolved
   Contract on the same Project Model and Structure. Match by owning
   Component and Endpoint identity. Report missing or changed caller,
   request, reply, effect, and Trait declarations before any Solution
   or implementation comparison.
4. Exercise the ordered handoff in a disposable DuckDB database. Use
   the approved catalog and real compiler outputs. Verify successful
   publication and explicit rejection of missing or inconsistent
   inputs. Retain evidence of the exact input and output basis.

### Disposable foundation result

The Beta Model publishes the Formal Contract Template with embedded
Access. The Lean verifier compiled 395 Manifest modules and exported
26 resolved Templates. In disposable DuckDB, Structure read the
published Model and resolved two Components and three Endpoint
Identities. Seven invalid Structure inputs were refused. The Canon
Contract readback used the same Model and Structure basis.

The two C218 Contracts agree with Canon on callers, requests and
replies. Their file effect declarations still lack the Endpoint-specific
operation sets. That first C213 comparison found differences in
caller admission, Project scope, and evidence for Done. The review
below adds declaration checks for all three. Exact IPC and commit
bindings remain open before changing Solutions or binding new
implementation behavior.

### Canon responsibility review

- Project Model owns Model Manifests and resolved Templates. Project
  Structure owns only Project, Component, and Endpoint Identity.
  Formal Spec owns Access and Contracts, then Solutions. Retired Seed
  and standalone Boundary sections do not trigger Beta builds.
- The three builders use the DB Adapter and each writes its own
  published tables. Shared Canon build records retain their builder
  identity. The As-Is Publisher reads implementation staging, Model,
  and Structure. Spec-versus-Real comparison owns the To-Be read.
- Engine Runtime can request Structure and Formal Spec builds. The
  Model rebuild preserves its approved Component caller scope,
  including Runtime and API Backend. Actual IPC admission and commit
  receipts require the real transport and DB bindings.

## Failure rules

- **100% error handling.** Every reachable failure path has a declared outcome. Each failed invocation returns one failure report containing its errors and any confirmed partial effects or unknown outcome. Unverified failure paths block a pass.
- **Zero automatic retries.** A failed or unknown attempt ends the invocation. A later attempt requires a new caller request.
- **Zero custom rollbacks.** Do not add compensating code to reverse application effects. Native database transaction rollback and abort are allowed.

## Behavior Traits and Lean primitives

- Use Method Standards for artifact rules inherited by a Component and its descendants. Use Behavior Traits for obligations referenced from Contracts and Solutions. Author each Trait as a separate Atom. The Contract or Solution must adopt it explicitly within the owning Component's subtree. Python prepares inputs, runs checks, and records evidence.
- Default to explicit error delivery, status derived from errors, confirmed success, complete Solution paths, and declared calls and effects. Use 400 and 500 for invalid input and internal error within the Beta HTTP scope.
- End a failed invocation with one report. Prohibit automatic retries, fallback, custom undo, and elapsed operation deadlines. Preserve native DB transaction abort, cancellation, and independently confirmed effects.
- Require an Endpoint that opts in to idempotency to declare equivalent requests and the relevant state, then prove that a repeated request preserves that state. Idempotency grants no replay.
- Compile the Specs against their Access and the Contracts of the Endpoints they call. Verify the bound implementation separately. Retain a valid control and a deliberate contradiction for each checked Policy. Report unbound behavior as unverified.

The [C213 pilot](../../../LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/_SPEC/FORMAL_LEAN/policy-library/README.md) compiles the Behavior Trait Atoms and rejects 14 deliberate contradictions.
Six proofs run against the actual C213 publication decision in the Model verifier.
The Model and Structure exports match the previous build.
DB commit and public reply evidence remain open. Atom Lifecycle is the second pilot.

The Programmatic Beta migration gives Method Standard and Behavior
Policy separate Model templates. It maps four source rules to Method
Standards and retains the execution rules in Behavior Trait Atoms. The Beta verifiers read their existing Lean statement limit
from the Method Standard. Configured Current gates keep their scope.

The rule inventory now has four C200 Method Standard Drafts and
11 Behavior Trait Drafts. The C213 Model Engine explicitly adopts
its applicable Traits. Its Endpoint distinguishes no Project input from a committed
build. An empty Project input returns no commit receipt and changes
no Last handled hashes. The qualified Solution tests exact commit
receipt structure, all-skipped failure, read failure, and unknown
commit. Runtime publication and caller delivery remain open.

## Component Access and Endpoint Contracts

- Use one `access` declaration and one or more named Endpoint
  declarations in each component's Formal Contract. Keep permitted
  imports, outbound calls, and exact DB RO and RW scopes in Access.
- Use the shared `ApcContract` and protocol-specific extensions for
  IPC, imports, HTTP, and SOAP. An IPC binding declares the socket
  transport and message protocol. The request names the Endpoint.
- Declare reply and Behavior Traits in the Contract. Declare each
  possible side effect explicitly and select its permitted scope from
  Access. Preserve the existing Endpoint inventory and authority.
- Start with C213 and verify that sibling Endpoints can share Access
  without acquiring undeclared side effects. Check which existing
  Behavior Traits apply at the Contract. Retain existing Solutions
  and their checks while the Contract primitives are adopted.

C213 adopts error classification and status derived from errors.
C218 shares one Access declaration across its two admitted Atom
Lifecycle Endpoints. Confirmed success and full failure delivery are
candidates for the Contracts. Close them against the actual reply and
effect evidence. The C213 IPC address setting and wire protocol still
need a verified binding.

For C213, `done` means the invocation ended. The `result` is `success`
or `fail`. Failure includes errors. Either result can include warnings.
A build returns success after a confirmed publication or after finding
the same Model already published. Empty Project input produces the
Canonical Model. A nonempty Project roster whose Manifests are all
skipped fails with diagnostics.

Read and Compile cannot report writes. Publish confirms the exact
candidate and basis for the existing attempt ID. Record can confirm
only its own writes. Keep the DB commit receipt internal.

Use the Relation Manifest's allowed source and target Nodes and the
canonical Atom ID rules to validate Relation references. Compile L1
and L2 as the base phase. Process L3 one Manifest at a time. The parent
and resolved Lean imports determine which Manifest is ready.
Try each ready Manifest against the accepted Model. Keep the first
valid contribution to each module and warn about later candidates.
Skip invalid Manifests and import cycles. A rejected whole-Manifest
override leaves the accepted Model in place. Return each warning with
the build result. Publish the final Model once if its content differs
from the published Model.

C213 reads Active Manifests from `atom_processor.mrt_atoms` through
the DB Adapter. Processors read published DB tables. Loaders and the
staging-to-MRT path supply those tables. Canonical verification of
packaged source is a separate build concern.

The C213 DB binding and its end-to-end verification are deferred.
When this work resumes, verify C213 from `mrt_atoms` to publication in a disposable DB. Invoke
the real Model Engine, apply a valid override, and warn on a rejected
override. Read back the Model and resolved Templates and verify the
published identifier against that content. Include empty input and
all-skipped inputs. The C213 build currently takes an effective Model compiler callback. The DB-backed entry point and evidence remain open.

C218 declares each Endpoint's observable result and errors. The Tool
keeps its file-operation choices and receipts internal. Its Access still
declares the File Adapter permissions. Preserve the existing replies as
the Canon comparison reference and review the reply change before binding
the Draft to an actual caller.

- **Isolated Contract.** Check one Endpoint Contract and its Access.
  Multiple Endpoints in a Component may use the same Access declaration.
- **Parent and child.** Check child Access against the direct parent's
  declared limit in Project Structure. Compare imports, calls and exact
  DB RO and RW targets. A limit grants the parent no direct Access.
- **Siblings and peers.** Resolve each declared call to one Endpoint
  and each declared import to one export. Require consumer Access and
  provider admission. Check call request types, reply types, and the
  caller's declaration of direct and delegated callee effects.

The pilot parent limits and adapter import checks cover C213 and C218.
Use Contract fixtures for nonempty typed call declarations until both
sides of a real call use them.

## Atom Revision Lifecycle Tools pilot

### Formal Spec and Endpoint map

Keep the C218 Component and its two Endpoint identities. Use
AN-S-5325@2-draft, AN-S-5366@2-draft and AN-S-5367@2-draft as the
starting declarations. Review and compile the Contract before its
Solution, then bind each to the realization.

- `atom_lifecycle_create_update_atom` accepts a revision write request.
  Map the admitted create, revise, copy and edit cases to the requested
  identity effect and the affected revision. Confirm the exact admitted
  cases from the Contract and Model.
- `atom_lifecycle_change_atom_status` accepts a revision selection and
  an explicit destination. Map the resulting revision and any related
  effects to the compiled Lifecycle decision.

Pin the compiled Model and Structure. Reference the Model's Atom and
revision declarations, its five Role-specific Lifecycle Manifests and
its Population Constraints. Resolve allowed values, transitions and
validation obligations through those declarations. Keep them in the
Model as the single source of truth.

Use Component IDs in authored cross-Component Lean imports. Resolve
each ID to the owning Component's public Lean module. Component names,
folder paths, and Atom references are source metadata.

Declare tool-specific Access, requests, typed replies and observable
effects in the Contract. Use the Solution to show how each Endpoint
resolves the revision, applies the Model decision and checks the
resulting file effects. Bind success and failure delivery to evidence.
Model each Solution as conditional paths that call declared Endpoints
or perform local actions. A Basic Endpoint has no descendant Endpoints.
Include its observable actions and branches in Lean. Use short prose
for intent and source notes that help readers understand the Solution.

Bind each Endpoint to its actual exported handler and source region.
Inventory the Backend and MCP registrations that expose it. Keep C218
and Current C111 bindings explicit. Report unmapped declarations,
extra registered commands and compatibility translations. Require
source or route evidence before attributing a Current handler to Beta.

### Behavior Traits

Use Atom Revision Lifecycle Tools as the C218 Component name. Preserve
its Component ID and both registered Endpoint names.

Review the existing Traits before proposing new ones. Apply a Trait to
each Endpoint Contract or Solution where it expresses an observable
obligation or supplies a useful check. Reuse the existing typed errors
and the applicable checks for delivery, declared access and effects,
confirmed success, and the admitted Model. Record the adoption site and
the evidence each check requires. A passing formal control alone does
not qualify a Current route.

Review the remaining obligations after that comparison. Propose a new
Trait only for a reusable obligation with an observable predicate and
accepted and rejected controls. Keep lifecycle rules in the Model and
Endpoint-specific behavior in the Contract or Solution.

Both C218 Contracts retain Typed Errors and adopt Reply Correlation
using the existing exchange ID. The Solutions use the compiled C213
Model to resolve the entity schema and check Status moves. Reuse the
existing file settlement checks for scoped effects and error delivery.
This slice needs no new Trait. Bring any missing reusable obligation
back with the bound realization evidence.

### Automated comparison with the existing Tools

Reuse the Realization Graph, Spec Bind, the C96 extractor and the
existing functional runners. Run the comparison against a pinned
implementation before repair. Use source locations and failing cases
to focus any manual inspection.

1. **Code to Lean.** Compare small deterministic decisions with the
   Model and Endpoint Spec when their translation can be validated.
   Retain the source mapping and the translation assumptions.
2. **Code to AST.** Compare extracted registrations, parameter shapes,
   calls, branches, handlers and effect sites with the Endpoint and
   Access declarations. Follow resolvable aliases and dispatch paths.
   Record dynamic or ambiguous targets as unverified.
3. **AST to Lean.** Feed typed facts with source locations into Lean.
   Check resolved reachability, required calls, reply delivery, failure
   paths and effect order against the Contract and Solution. Check the
   fact translation with accepted and rejected controls.
4. **Formal Spec to tests.** Generate accepted and refused requests
   and stateful sequences from the compiled Model and Contracts.
   Invoke the bound Tools in disposable Projects. Use the Model as
   the expected-state oracle and independently read back the carriers.
   Compare the reply, exact revision, changed paths and related effects.
5. **Runtime traces to Solution.** Observe actual dispatch, reply and
   file effects on the routes in scope. Use fault controls for missing
   or reordered effects, interrupted writes and failed readback.
   Check reported partial and unknown outcomes against the evidence.

Apply AN-T-4323, AN-T-4324, AN-T-4326 through AN-T-4328, and the
failure controls in AN-T-4492 and AN-T-4493 to this pilot. Exercise
every declared request case and Role lifecycle edge in the generated
matrix. Cover identity allocation and preservation, replacement
effects, readback, and invalid or stale revision selections.

Inspect the Current compatibility translator as one input to the
comparison. It contains status inference for an omitted promotion
target and separate Asset commands. Trace their registrations and
test reachability before reporting them as C218 mismatches.

### Pilot acceptance

Retain a coverage and discrepancy report keyed by Endpoint and claim.
Record the Model and Spec revisions, source commit, route, source
location or failing case, and expected and observed outcomes. Use
separate verdicts for demonstrated matches, mismatches and unverified
claims. Include bounded sequence coverage and the counterexamples
that show each comparison detects a relevant drift.

Retain the original comparison when a repair lands. Route confirmed
Model, Spec, realization and checker gaps to their respective owners.
Require an exact rerun before marking a mismatch resolved.

### Current C111 source repair

C111 resolves Status moves and their validation and replacement flags
from the policy generated by the compiled C213 Canonical Model. The
Endpoint verifier checks that the shipped policy matches that Model.
Current carrier compatibility still stores Ticket In Work as `active`
and Asset Done as `complete`. The Model decision uses the Beta names.

The tool requires an explicit promotion destination, keeps the selected
ID and Version, refuses conflicting same-ID Summaries on publication,
and does not replay an archive collision. Companion file moves preserve
descendant Statuses. Scope the runtime proof to the shipped C111 route.
Project Model activation, carrier migration, and full routed
qualification have separate evidence requirements.

## Endpoint code ownership

A Basic Endpoint has no sub-endpoints. Check all code owned by its
implementation. For an Endpoint with sub-endpoints, check its own
implementation after excluding the regions owned by those sub-endpoints.
Calls into sub-endpoints stay with the calling Endpoint. A shared
or unresolved helper requires its own binding or further evidence.

Use reviewed source regions to apply this heuristic. Classify Basic
Endpoints from the declared Endpoint hierarchy, independent of how
the implementation arranges its functions. A lexical boundary can
approximate ownership in the Python pilot.

## Declared Behavior Trait

Check observable source effects against the bound Endpoint Contract and
Component Access. A new effect without exact authority fails the
pilot diff check. Report unresolved targets or bindings for review.
Keep a read-only inventory of existing effects and their source locations.
Check existing callers and governing Specs before removing a finding.

Start with database copies and additional file creation. Include direct
process launches and explicit subprocess deadlines where the source
extractor can resolve them. Expand to other effects and languages only
with positive and negative controls. Keep unknown execution paths visible.
The pilot is separate from configured Static until its coverage is reviewed.

The Python pilot inventoried 42 candidate effects in 306 tracked C59
and release-tool files. Lean admitted the authority-bound fixture export
and rejected an added copy to a second destination. The C59 inventory
located creation and linking of the query generation used by Selected
Workbench. Its production authority and removal impact remain open.
The pilot accepts an explicit reviewed authority input. Catalog binding,
indirect effects, and further languages remain open.

## Acceptance

Record the exact Spec revision, bound implementation, and evidence for each check. Report unresolved behavior as unverified. Check that every enabled database opens before bootstrap publication and that a failed open prevents publication.

## Audited Problem coverage

Use AN-T-4476 as the coverage index for all 89 Problems, including Resolved cases. AN4 owns the SWE and QA Policies and runs the Model and ONT checks and the Contract and Solution checks. AN0 receives the two authority reports.

For each Problem, select the exact governing claim and record the checker or case that would detect the defect. Keep unresolved claims unverified. A passing check requires a valid control and a counterexample for the observed fault.

### Policy coverage acceptance

Assign all 89 audited Problems to AN-S-5422. Apply AN-S-5421
where an executable source predicate applies. Include Resolved
Problems and retain their regression case. Keep the exact authority
dependencies in AN-T-4476 and the two AN0 reports. Implement and run
the remaining SWE and QA checks in the existing suites.

### Tasks

- AN-T-4477 · Draft the SWE Policy for static enforcement of programmatic claims
- AN-T-4478 · Draft the QA Policy for verification evidence and generated regression cases
- AN-T-4479 · Hand off Model and ONT coverage gaps to AN0
- AN-T-4480 · Hand off Contract and Solution coverage gaps to AN0
- AN-T-4481 · Run Model Manifest and ONT Policy checks against admitted sources
- AN-T-4482 · Run Contract and Solution checks against bound behavior

- AN-T-4485 · Distinguish optional diagnostics from hidden primary failures

- AN-T-4486 · Check explicit failure delivery at operation boundaries
- AN-T-4487 · Check expected filesystem outcomes without hiding I/O errors
- AN-T-4488 · Distinguish subprocess shutdown from operation replay
- AN-T-4489 · Check diagnostic preservation and parse-only alternatives
- AN-T-4490 · Detect missed retries and unreported failure effects
- AN-T-4491 · Bind SWE and QA failure patterns to executable controls

- AN-T-4492 · Compare resolved failure paths with Lean Policy
- AN-T-4493 · Run behavior controls for the formal failure patterns

## Audit verification checkpoint

AN-S-5421 and AN-S-5422 are Policy Drafts. Both Formal Claims compile
with Lean 4.31.0. AN0 received AN-T-4483 and AN-T-4484 for authority review.

The registered Model test checks authored Relations against the admitted
Model. The registered Active C116 test rejects a success path without its
required upstream dispatch effect.
Both controls passed in f40c2ef523.

### Authority handoff

- **Model and ONT · AN-T-4483@1-draft.** AN-S-3175@8 supplies the allowed
  Relation names from the admitted Model. AN-S-3047@51-draft supplies the
  Kernel outcome. Keep the valid Atom queryable, omit the invalid edge,
  and retain an ingestion issue with the Atom reference and source path.
  AN4 owns the routed control for this outcome.
- **Contract and Solution · AN-T-4484@1-draft.** The earlier control checks
  delivery to the coordinator. AN-S-5301@3-draft and AN-S-5186@9-draft
  require C116 to deliver the reply to the caller on each covered success
  path. Check that removing only this delivery fails verification even
  when dispatch and the terminal value still match. The Solution answers
  the exact Draft Contract at commit `03de3676949d333e53282a9aa1c60a02a784c1e8`.

AN4 owns checker implementation, verification, and the SWE and QA
Policies. Record each result against the exact claim in AN-T-4476.
Keep both new cases unverified until their independent evidence is recorded.

AN-T-4476 remains the coverage index. The remaining Problems need
their bound checks and evidence. These runs qualify the exercised cases.

### Reviewed authority checks

**AN-T-4411.** An isolated Current Studio at `19b69f49ff`
reached ready state. MCP and Workbench queried the same Model. Both
retained AN-S-900000, omitted its IS_REFERENCE edge, and returned the
undeclared_relation issue with its carrier path and AN-S-900000@1.

Model SHA-256 `25f9c2f0e019241c44ec2222e38ff9285996ec42a360b1e313cb983898ddeaec`.

**AN-T-4460.** The C75 reader accepted AN-S-5301@3-draft and
AN-S-5186@9-draft from `03de367694`. Lean matched dispatch, reply delivery,
and the terminal outcome on all five declared paths. Both omitted-reply
controls preserved dispatch and terminal output and failed delivery.
The C116 HTTP harness independently observed JSON status and body on
all five paths with a controlled coordinator. The legacy argument
predicates and unrelated Boundary semantics remain unverified in Lean.

### Policy coverage review

The index covers 41 Active and 48 Resolved Problems. All 89 use QA.
Thirteen also use SWE Static checks. Both Policy Drafts compiled in
Lean 4.31.0. The selected AN-S-5050 rule and C96 agreed at 150 and
151 Statements. The focused Static and Functional runs passed 38
tests and 10 subtests. These runs verify their selected cases.

### Optional diagnostic verification

AN-T-4485 adds the first pattern. The checker recognizes dropped JSON
entries used only in an exception note. It clears the finding only
when a guarded local note preserves the same primary exception.
C81's helper now reports review because caller delivery is unresolved
in the scan. Its focused runtime test preserves the startup failure.

The matched 1,461-file scan retained all 25 findings with unchanged
confirmed source anchors. Four more were matched after source movement.
The other three historical retry paths now surface the errors instead
of immediately replaying the operation. The current scan identifies
C81's cleanup exception at the point where it can replace the build
failure.

### Reviewed failure-pattern verification

AN-T-4486 through AN-T-4491 implement resolved response, filesystem,
subprocess, parser, and replay checks with the C96 failure-pattern
controls. AN-S-5421@1 and AN-S-5422@1 record the SWE and QA obligations.
C63 tests nonempty-directory retention and explicit removal denial.
C116 and C43 controls cover caller reply and child settlement.

The candidate scan read 1,462 Python files. It retained
64 warnings and removed four review candidates with
resolved filesystem evidence. Unbound callers, grammars and child state
remain unverified. The Policy revisions remain Draft.

### Resolved path and generated QA verification

AN-T-4492 exposes ordered AST and Realization Graph facts from C96
for Lean. The SWE Policy checks delivery, effect certainty, replay,
and custom undo. Unresolved behavior stays unverified. The existing
Static gate retains its current entry point.

AN-T-4493 checks nine fault scenarios in direct and wrapped Python
forms. Lean generates four effect-certainty expectations for QA,
each with an observed valid and invalid reply. The native abort
control reads back actual SQLite state. These controls qualify the
exercised patterns; the audit index tracks the remaining Problems.
