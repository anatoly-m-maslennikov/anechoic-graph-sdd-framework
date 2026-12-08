---
atom_family: TKT
atom_id: AN-T-4476
container:
  component: C00
priority: 2
context:
  template: spec_proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T18:26:16.335550+00:00'
---

## Summary

Prevent audited Problems with formal Spec and generated checks

## Proposed Spec

Apply this proposal to the 89 Problems filed by AN-T-4475, AN-T-4386 through
AN-T-4474. Their Active or Resolved status records incident disposition.
Coverage requires a separate check with evidence. Extend the existing
verification Epic AN-T-4321 and the C75 Spec Engine as work is approved.

### Reject contradictions before implementation

Use the existing Model and C75 gates before admitting a Ready or Active
Spec. Evaluate the full selected declaration set, including its exact
Project and Framework authority. Drafts can carry unresolved claims.
Required unresolved claims prevent a verified admission.

| Earliest check | Problems | Requirement |
| --- | ---: | --- |
| Model admission | 9 | Reject declarations and authored inputs that violate the effective Model. Generate carrier controls from the same schema. |
| Formal Contract | 19 | Check admitted input classes, typed outcomes, effect grants and offering completeness. Derive registered interfaces and validation cases from the owning Contract where supported. |
| Formal Solution | 20 | Check all reachable admitted paths. Require declared replies, ordered effects and preserved state. Reject a reachable contradiction even when a branch has no label. |
| Spec binding | 4 | Resolve exact revisions, semantic addresses and approved capability scope before accepting a formal claim. |
| Preflight and evidence | 23 | Match the actual assignment, source, runner, Project, image or probe to the selected declaration before effects or a success verdict. |
| Static | 5 | Check resolved Realization and effective settings. Send heuristic candidates to optional review. |
| Runtime | 9 | Observe external resources, delays, scale, entropy or tool performance under the declared profile. |

These counts identify the earliest useful check for each Problem.
The check proves the admitted declarations or bound evidence at that
stage. Use the existing QA case to establish implementation behavior.

### Harden existing authorities

Use the compiler's normalized data to construct artifacts it already
owns. Generate Tool catalog entries and case inputs from the selected
Contract. Use admitted Model schemas for creation eligibility, names
and values. A source check covers manual realization that remains.

**Model and Project Model.** Apply AN-S-149@7, AN-S-3160@40,
AN-S-3175@8 and AN-S-4913–4915. Resolve one declaring source, qualified
names, relation endpoints, section rules, status scope, creation
eligibility and inherited fixed values from the selected Model.
Reuse the existing grammar for computed names. Require exact allowed
expression and override rules before adding new forms.

For AN-T-4411 the invalid edge must stay out of the graph. The separately
reviewed C59 Draft retains the valid Atom and issue and keeps unrelated
queries available. For AN-T-4391 an invalid required Model source can
block that Model's admission. Granting or refusing a retired template
for new writes is separate from reading its historical revisions.

**Contracts and Solutions.** Reuse C83 source binding, C85 normalized
claims, C86 validation, C88 comparison and C92 generation. Bind each
Solution to the exact Contract. Reject admitted cases with no applicable
branch, conflicting simultaneous choices, missing terminal outcomes,
or forbidden effects. An explicitly declared wait or choice follows its
own semantics. Check effect cardinality and order independently of the
terminal result.

Give an explicit failure reply and effect certainty to each applicable
failure branch. Keep the shared diagnostic shape and failure ownership
in AN-S-5071@3 and AN-S-5072@4. The owning Contract declares caller
delivery. The Solution declares its ordering, side effects and diagnostic
count. Allow native transaction abort within its declared boundary.
Use the reviewed C116 Draft pair as the reply-delivery control.

A request–reply operation succeeds when it delivers the declared answer
to the requesting Component at the Contract's caller-facing boundary.
The Solution may record internal completion before delivery. Allow a
success terminal only after the delivery transition on every reachable
path, regardless of its branch label. An unresolved delivery leaves
success unverified.

AN-S-5072@4 still cites archived AN-S-1252@17 and AN-S-1255@14 in
prose. Review the binding against Active AN-S-1252@18 and AN-S-1255@16
before using it as Current authority. Preserve intentional history
pins for historical replay.

**Bindings and preflight.** Name the selected Project, exact source
revision and mode, the admitted entry point, and the approved effect
scope using existing evidence fields. Reject an archived pin in a
Current role, a stale Model address, a wrong target, or a narrower
capability than the approved cases. An ambiguous Operator request
requires an Operator decision. A reviewed Draft comparison pins its
own candidate set.

Reuse AN-S-3346@5 and AN-S-4735–4738 for the check phases and candidate
qualifications. Validate runner and tool prerequisites, immutable image
and target identity, exact error outcome and required chronology before
counting a pass. Keep observed timing and capacity in the declared
workload and resource profile.

**Static and optional review.** Keep AN-S-5050@4, AN-S-5212@2 and
AN-S-4740@4 as governing source and boundary rules. Apply the Draft
AN-S-5421 and AN-S-5422 evidence rules at their relevant gates.
An enabled hard gate needs a resolved fact that proves a violation.
If a result can be a false positive, offer it as optional review.
Retain its counterexample and narrow the pattern before raising it to
hard enforcement. A required unknown prevents a verified result
without labeling the source a violation.

### Where each claim belongs

- **Model Manifest or ONT Policy.** Declare valid identities, relationships,
  values, cardinalities, and instance rules. Carry existing Model terms into
  the Project Model. Keep parsing, issue reporting, and startup behavior in
  the owning Component.
- **Component Manifest and Contract.** Declare Boundary grants, endpoint
  inputs and outputs, transport, supported modes, observable effects,
  error outcomes, and fields that an operation must preserve.
- **Solution.** Declare transitions, dependencies, ordering, effect counts,
  and publication conditions that implement the Contract. Reuse its
  types and postconditions. Give each declared success or failure path a
  terminal outcome.
- **SWE Policy.** Require implementation-wide rules such as shared diagnostics,
  configured timeouts, and proven static violations. Attach their checker
  packages through Spec Bind. Extend a current Policy where it already
  owns the rule.
- **QA Policy.** Require the case dimensions, negative controls, execution
  entry points, and evidence for each claim. Use the existing Static,
  Functional, and packaged E2E or canary entry points.
- **MTD Policy and QA checks.** Record Operator-approved scope, worktree,
  and requested reporting mode before assignment or effects. Check only
  the approved structured scope. Interpret ambiguous chat with the Operator.

### What to make executable

Reuse normalized declarations and the C92 bounded framing pattern. Add
machine-readable facts only where the coverage below needs them. Each fact
lives in the governing Manifest, Contract, Solution, or Policy. QA uses
those facts to derive the expected results.

| Fact | Minimum needed | Checks it enables |
| --- | --- | --- |
| Identity and authority | Exact Spec revision, operation, selected Project, active mode, and source binding | Resolve stale pins and compare routed identity with requested identity. |
| Inputs and outcomes | Schema, admitted partitions, failure code, declared output fields | Generate valid, malformed, retired, and boundary values. Check each route against a declared result. |
| Effects and transitions | Permitted target, precondition, terminal result, effect count, preserved fields, and prerequisite order | Check AST or graph facts, prove bounded traces, and assert observed effects. |
| Operational envelope | Selected image and host profile, fixture scale, contention or fault, declared capacity, and any qualified performance target | Run the same controls through the real interface. Measure separately from runtime cancellation. |
| Check evidence | Exact claim pin, bound subject, case, expected predicate, actual observation, and classification | Detect stale tests, skipped phases, wrong receipts, and false passes. |

The simple checker consumes canonical Model data, Spec Bind, the
Realization Graph, AST facts, build inputs, and receipts where relevant.
Use it for exact membership, file size, policy settings, target identity,
and known call or effect violations. It must distinguish confirmed
violations from incomplete analysis.

Use Lean for inheritance and relation invariants, transition reachability,
branch completeness, and effect ordering when those facts are modeled.
Retain a counterexample for each omitted branch or forbidden effect.
An unresolved call, alias, or translation leaves the affected claim
unverified. A proof over the declared machine establishes that machine's
property. A proof about code also requires a checked translation from the
bound implementation and its modeled dependencies.

Generate test cases as data and run them with existing harnesses. Generate
inputs, traces, and assertions from declared fields and outcomes. Keep
fixtures for locks, restart, filesystem events, large data, and production
packaging in the owning test package. A case can combine generated
assertions with a fixture that supplies an observed failure condition.
Record the seed of any generated random case to replay a failure.

For each Problem, record the exact adopted claim and a named check/case.
Require a faulty negative control and a valid positive control. Prefer the
original failure input, old source, or a minimal mutation of the fixed
behavior. Preserve an unverified result when a fixture, executable claim,
or replay is missing. A passing parity comparison also needs an
independent expected output. An Active Problem stays Active until its
closure evidence is met.

### Policy and claim changes

The table names claim packages for the matrix. Each row identifies the
primary change. A package may reuse a Policy and add a Component-specific
Contract or Solution condition.

| Claim | Owning Spec and proposed change |
| --- | --- |
| **Authority** | ONT Manifest or Policy for valid declarations, typed Relations, inheritance, and Status authority. Add a C75 QA Policy for exact pins, admitted carrier sections, and equivalent validators. Preserve C14's Project-specific authority. |
| **Entry points** | C15 SWE Policies AN-S-5071 and AN-S-5072. Bind each registered entry point to the shared diagnostic boundary. On failure, require one named diagnostic on the shared sink and the declared response or exit outcome. |
| **Routes** | C43, C116, and C117 Contracts. Declare the offered operation matrix, request preservation, response framing, error shape, and Project identity per route and mode. |
| **DB effects** | C14 and DB Server Boundaries, and C43 and query-history Solutions. Separate query completion from auxiliary history writes. Declare lock ownership, one history record per Run, admitted cross-database access, and restart guarantees. |
| **Lifecycle** | C35 Contract and Solution. Declare valid transitions, copy identity, fields preserved on a no-op, and the exact source read scope of a single-Atom action. |
| **Publication** | C30, C50, C59, and C62 Solutions. Declare accepted Model inputs, cache compatibility, a coherent visible generation, and the diagnostics and prior state after failed publication. |
| **Source capture** | C30 Contract and Solution. Declare parser equivalence, symlink policy, path ownership, issue lifetime, and the terminal behavior of watcher loss already admitted by the route. |
| **Flow** | Owning Component Solution. Give events prerequisites, effects, and explicit terminal outcomes. Declare cancellation after actual dispatch and verify each reachable path. |
| **Static gate** | C96 QA Policy and existing SWE Policies, including AN-S-5050 and AN-S-5212. Bind active limits to checker configuration. Admit only sound findings. Execute declared test selectors in their supported runners. |
| **Release** | C63, C81, and C96 QA and operating claims. Extend AN-S-4735, AN-S-4737, and AN-S-4738 for exact target identity, preflight, actual health probes, diagnostic retention, and workload qualification. |
| **Evidence** | QA Policy for comparisons and regression reports. Check exact source, build, endpoint, independent expected output, chronological prerequisites, and recorded execution. |
| **Approved scope** | MTD task and assignment scope plus QA preflight and receipt verification. Check writable paths, declared effects, and Spec intent against the selected task and the Operator-approved scope. |

### Start with the existing gates

1. Extend C92's current framing generator in AN-S-5017 with the next
   supported case type. Use the existing C74 generated framing test as the
   positive and negative control pattern.
2. Exercise three cases end to end. Check an undeclared Atom Relation
   (AN-T-4411), a missing delivery effect on a success branch (AN-T-4460),
   and mismatched packaged and intended release targets (AN-T-4469).
3. Bind the remaining cases to their owning Specs and runners. Keep one
   case where several Problems share a check, with each Problem explicitly
   traced to the condition it covers.

### Adoption decisions

Apply a streaming parity test only when streaming is offered for that
mode. The Current streaming work was deferred. Keep the old selector and
the old startup deadline as historical fixtures where relevant. Establish
the current Config or release budget before making a performance failure
block a gate. The release-version discrepancy can be detected by comparing
the selected deployed and allocation-basis versions. The audit established
no rule that a lower version must block release.

An approved task can allow a scope change. The check verifies that the
record exists before writes or delegation. For a vague request or a newly
proposed restriction, the Operator still decides the accepted intent.

## Policy coverage

AN-S-5422 covers every audited regression. AN-S-5421 additionally
governs the cases that have a concrete source-code predicate. The
existing Model, Contract, and Solution own the expected behavior.
The Policy assignment applies to Active and Resolved Problems.

Use the existing checker or harness where it can exercise the condition
in the table. Record the executed case separately. Retain the historical
input and assertion for each replaced rule. An obsolete rule stays
available for a historical replay. Use the selected current rule for a
current verdict.

For a scope or evidence failure, compare actual actions and receipts with
the recorded Operator decision, selected source, and requested target.
Obtain a decision for an ambiguous scope. A failed test or an observed
symptom does not establish an additional Model rule.

### Remaining authority work

These are the unresolved formal declarations or bindings identified in the
authority review. They retain their QA cases. Cases with an existing rule
stay with the check owner for verification.

- AN-T-4395 · Verify the concrete Seed Process field binding. Add it in the owning formal Boundary if it is missing.
- AN-T-4416 · Define which computed Strings the existing Property-name grammar admits. Reuse evaluated names for identity and duplicate checks.
- AN-T-4417 · Pin the Work Report Details section authority. Keep the shared-validator assertion unverified until that rule is declared.
- AN-T-4447 · Pin how inherited fixed values coexist with per-class defaults. The existing fixed-value invariant remains authoritative.
- AN-T-4473 · Express the accepted allocation guarantee in the executable C35 Solution and bind the implementation observation.

AN-T-4411 and AN-T-4460 have reviewed Draft authority and separate
executed checks. Their remaining authority step is adoption of the
reviewed revisions. AN-T-4391 remains a separate required Model-source
admission and diagnostic case. AN-T-4459 remains a fixture verification
case until evidence identifies a specific missing declaration.

### Coverage index

| Problem | Disposition | Earliest useful check | Governing Policy and rule | Check | Case and expected outcome |
| --- | --- | --- | --- | --- | --- |
| [AN-T-4386](../../ISSUES/AN-T-4386-PROBLEM--c115-darwin-startup-failed-before-dispatch-on-a-querylog-lock-conflict.md) | Active | Runtime | QA · Behavior and effects | Fixture | Hold the separate history lock on Darwin. Assert the declared startup outcome, no dispatch before admission, and one explicit lock diagnostic on refusal. Use the lease-file case as a control. |
| [AN-T-4387](../../ISSUES/AN-T-4387-PROBLEM--c115-isolation-test-expects-obsolete-draft-wording.md) | Active | Formal Contract | QA · Generated controls | Static + Generated | Resolve the exact C115 Contract and compare allowed operations as structured grants. Generate one allow and deny case per admitted operation. Reject a stale prose expectation. |
| [AN-T-4388](../../ISSUES/AN-T-4388-PROBLEM--one-public-run-produced-three-querylog-records.md) | Active | Formal Solution | QA · Behavior and effects | Generated | Run one public query and look up its request ID. Assert one history record when logging is enabled. Count dispatch separately. |
| [AN-T-4389](../../ISSUES/AN-T-4389-PROBLEM--empty-deferred-array-metadata-differs-across-current-and-c115.md) | Active | Formal Contract | QA · Behavior and effects | Generated | Page an empty deferred array through both admitted modes. Assert has_values is false from the result schema. Include a nonempty control. |
| [AN-T-4390](../../ISSUES/AN-T-4390-PROBLEM--query-history-lock-delayed-c115-completion-after-the-row-was-delivered.md) | Active | Formal Solution | QA · Behavior and effects | Fixture | Hold the history write lock after a row arrives. Assert the query completion frame does not depend on releasing that lock. |
| [AN-T-4391](../../ISSUES/AN-T-4391-PROBLEM--backend-api-tests-failed-during-kernel-startup.md) | Active | Model | QA · Exact authority | Fixture | Boot the Backend API using the RMED-retirement fixture. Validate the governing references and run the two public Tool API cases after admission. A boot failure counts as failed verification. |
| [AN-T-4392](../../ISSUES/AN-T-4392-PROBLEM--selected-host-test-fails-under-the-recorded-import-mode.md) | Active | Preflight and evidence | QA · Suite execution | Fixture | Collect and run the Selected-host fixture under the declared pytest import mode from a clean package. Assert the case executes and its support imports resolve. |
| [AN-T-4393](../../ISSUES/AN-T-4393-PROBLEM--docker-startup-uses-a-local-error-handler-instead-of-the-shared-decorator.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Check the Docker entry point binding. Inject a startup exception and assert one shared diagnostic and the declared unsuccessful exit. |
| [AN-T-4394](../../ISSUES/AN-T-4394-PROBLEM--mcp-startup-entry-points-use-a-local-error-wrapper.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Resolve the MCP startup registrations. Inject a startup failure in each and assert the shared diagnostic and the declared response or exit. |
| [AN-T-4395](../../ISSUES/AN-T-4395-PROBLEM--manifest-reader-rejected-documented-sections.md) | Active | Model | QA · Generated controls | Generated | Select each active Seed and Process section schema. Validate the documented carrier shape and fail on an undeclared section. Test the live reader and the formal validator. |
| [AN-T-4396](../../ISSUES/AN-T-4396-PROBLEM--spec-copy-can-archive-the-source-revision.md) | Active | Formal Solution | QA · Behavior and effects | Generated | Publish a copy of an Active Spec. Assert the original ID, revision, and status are preserved and the copy receives a distinct ID. |
| [AN-T-4397](../../ISSUES/AN-T-4397-PROBLEM--route-matrix-fails-under-pytest.md) | Active | Preflight and evidence | QA · Suite execution | Fixture | Run the route matrix in the supported pytest mode. Assert the matrix reaches dispatch cases and records their outcomes through the runner's supported result interface. |
| [AN-T-4398](../../ISSUES/AN-T-4398-PROBLEM--production-single-atom-actions-took-minutes.md) | Active | Runtime | QA · Operational profile | Fixture | Time the observed single-Atom operation at its public entry point on the retained corpus. Record phase durations and read counts. Enforce a limit only after the owning Spec defines one. |
| [AN-T-4399](../../ISSUES/AN-T-4399-PROBLEM--broader-lifecycle-test-failed-on-ticket-promotion.md) | Active | Formal Solution | QA · Behavior and effects | Generated | Promote a valid Ticket from a migrated native Project and assert its declared Container is retained. Pair it with an invalid Container that fails before effects. |
| [AN-T-4400](../../ISSUES/AN-T-4400-PROBLEM--unchanged-draft-submission-refreshed-updated-at.md) | Active | Formal Solution | QA · Behavior and effects | Generated | Submit an identical body and remove zero Relations. Assert the revision and Updated At are unchanged. A content change is the positive mutation control. |
| [AN-T-4401](../../ISSUES/AN-T-4401-PROBLEM--entity-graph-renderer-reports-one-failure-twice.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Inject an Entity Graph render error. Observe one diagnostic on the shared sink and one unsuccessful exit, with no second diagnostic for that invocation. |
| [AN-T-4402](../../ISSUES/AN-T-4402-PROBLEM--workbench-cancellation-test-never-reaches-child-dispatch.md) | Active | Formal Solution | QA · Behavior and effects | Fixture | Require a child-dispatch observation before cancellation. Then assert the admitted terminal outcome, lease release order, and absence of a replay. |
| [AN-T-4403](../../ISSUES/AN-T-4403-PROBLEM--current-streaming-route-returns-workbench-unavailable.md) | Active | Formal Contract | QA · Behavior and effects | Generated | For each mode that declares streaming, run the bounded stream fixture and assert dispatch, response framing, and full row count. Verify deferred modes against their declared response. |
| [AN-T-4404](../../ISSUES/AN-T-4404-PROBLEM--workbench-event-relay-emits-failures-outside-the-shared-decorator.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Check the registered Workbench event relay. Inject a callback failure and assert one shared diagnostic with the operation identity. |
| [AN-T-4405](../../ISSUES/AN-T-4405-PROBLEM--two-worker-workbench-run-times-out.md) | Active | Runtime | QA · Operational profile | Fixture | Run the exact two-worker Workbench case. Assert the declared terminal outcomes and record ownership and lease state when a case misses its qualified budget. |
| [AN-T-4406](../../ISSUES/AN-T-4406-PROBLEM--save-view-times-out-after-pending-view-update.md) | Active | Formal Solution | QA · Behavior and effects | Fixture | Delay View Update, observe the Save event, and assert the declared order or explicit refusal. Require a terminal response for the requested Save. |
| [AN-T-4407](../../ISSUES/AN-T-4407-PROBLEM--grid-request-exceeds-five-second-deadline.md) | Active | Runtime | QA · Operational profile | Fixture | Replay the rebuilt-view grid workload and retain completion and lease evidence. Compare to the admitted performance target under the selected candidate profile. |
| [AN-T-4408](../../ISSUES/AN-T-4408-PROBLEM--formal-model-generator-still-pins-a-stale-structure-effect.md) | Active | Spec bindings | QA · Generated controls | Static + Lean | Resolve the admitted C93 effect and exact pin against C50. Reject the stale effect name and check every admitted caller branch. |
| [AN-T-4409](../../ISSUES/AN-T-4409-PROBLEM--lifecycle-still-read-the-prior-model-after-rebuild-publication.md) | Active | Formal Solution | QA · Behavior and effects | Lean + Fixture | Publish a successful rebuild with a new Model and edge. Assert subsequent lifecycle context and graph reads use the same admitted generation. |
| [AN-T-4410](../../ISSUES/AN-T-4410-PROBLEM--kernel-sql-read-handler-emits-failures-outside-the-shared-decorator.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Check the registered Kernel SQL read handler. Inject failure and assert a structured HTTP error and one shared diagnostic. |
| [AN-T-4411](../../ISSUES/AN-T-4411-PROBLEM--an-undeclared-relation-stopped-kernel-startup.md) | Active | Model | QA · Generated controls | Generated + Fixture | Select the admitted compiled Model. Retain the valid Atom, omit the undeclared edge, and query the exact issue path and Atom ref. Verify readiness and an independent valid query. |
| [AN-T-4412](../../ISSUES/AN-T-4412-PROBLEM--kernel-sql-write-handler-emits-failures-outside-the-shared-decorator.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Check the registered Kernel SQL write handler. Inject failure and assert a structured HTTP error and one shared diagnostic. |
| [AN-T-4413](../../ISSUES/AN-T-4413-PROBLEM--manifest-watcher-emits-failures-outside-the-shared-decorator.md) | Active | Formal Contract | QA · Behavior and effects / SWE · Entry-point diagnostics | Static + Generated | Check the Manifest watcher registration. Inject a failure in the normal background invocation and assert one shared diagnostic for it. |
| [AN-T-4414](../../ISSUES/AN-T-4414-PROBLEM--failed-local-release-startup-probes-were-unavailable-after-cleanup.md) | Active | Preflight and evidence | QA · Candidate qualification | Fixture + Receipt | Fail the packaged start_mcp probe. Assert the exact probe, exit outcome, and available diagnostic survive cleanup. |
| [AN-T-4415](../../ISSUES/AN-T-4415-PROBLEM--release-allocated-a-version-below-the-deployed-version.md) | Active | Preflight and evidence | QA · Candidate qualification | Receipt | Replay a candidate below the image serving the selected Project. Assert the receipt uses the observed deployed version and reports the mismatch. Enforce only the approved version rule. |
| [AN-T-4416](../../ISSUES/AN-T-4416-PROBLEM--lean-verifier-rejects-computed-property-names.md) | Active | Model | QA · Generated controls | Generated | Compare a literal name with an allowed computed String from the same owner. Refuse an invalid name or duplicate after evaluation. Run no new expression form until the grammar permits it. |
| [AN-T-4417](../../ISSUES/AN-T-4417-PROBLEM--shared-lean-validators-rejected-required-sections-on-six-real-carriers.md) | Active | Model | QA · Generated controls | Generated + Fixture | Validate the six pinned real carriers. Use the declared Entry Manifest Identity rules. Resolve Work Report Details authority before enabling that assertion. Include missing and undeclared sections. |
| [AN-T-4418](../../ISSUES/AN-T-4418-PROBLEM--frozen-c115-publication-exceeds-the-release-temporary-filesystem.md) | Active | Runtime | QA · Operational profile | Fixture | Use the frozen payload or a scale-equivalent fixture against the packaged staging path. Check terminal outcome, required capacity, and peak temporary storage against the allowed profile. |
| [AN-T-4419](../../ISSUES/AN-T-4419-PROBLEM--static-gate-failed-on-unclassified-dictionary-candidates.md) | Active | Static | QA · Generated controls / SWE · Resolved findings | Static + Generated | Run the checker on an unclassified dictionary candidate and a proven violation. Assert only the proven violation fails the gate. |
| [AN-T-4420](../../ISSUES/AN-T-4420-PROBLEM--event-scanner-reports-a-false-cutoff-after-method-rebinding.md) | Active | Static | QA · Generated controls / SWE · Resolved findings | Static + Generated | Compare a resolved method with a rebound same-class method before Event.wait. Require the latter to stay unresolved absent stronger evidence. |
| [AN-T-4421](../../ISSUES/AN-T-4421-PROBLEM--enabled-source-size-policy-skipped-the-module-size-limit.md) | Active | Static | QA · Generated controls / SWE · Effective settings | Static + Generated | Bind the checker to the current AN-S-5050@4 and exercise 150 and 151 Statements. Verify the effective enabled mode. Keep the old 6 KiB case only for a revision that declares it. |
| [AN-T-4422](../../ISSUES/AN-T-4422-PROBLEM--team-lead-continued-routine-status-relays-after-a-stop-instruction.md) | Active | Preflight and evidence | QA · Approved scope | Receipt + Generated | Replay a reporting-mode change that stops routine relays. Permit requested or blocking reports and reject a routine relay on that delegation lane. |
| [AN-T-4423](../../ISSUES/AN-T-4423-PROBLEM--qualification-stopped-on-a-0-4-second-telemetry-deadline.md) | Active | Static | QA · Generated controls / SWE · Configured timeouts | Static + Fixture | Check telemetry timeouts against the global configuration. Delay an otherwise successful telemetry probe with deadlines disabled. Assert it does not stop qualification through an ad hoc cap. |
| [AN-T-4424](../../ISSUES/AN-T-4424-PROBLEM--local-release-required-repeated-ad-hoc-scripts.md) | Active | Formal Contract | QA · Candidate qualification | Fixture | Run supported Local Release start and every admitted continuation from a disposable Project. Require a terminal result using only declared entry points. |
| [AN-T-4425](../../ISSUES/AN-T-4425-PROBLEM--static-reported-missing-ec-only-after-running-the-suite.md) | Active | Preflight and evidence | QA · Suite execution | Fixture | Launch a suite that declares the missing tool as required. Assert preflight fails before running tests. If the checker is retired, assert it is absent from the selected suite. |
| [AN-T-4426](../../ISSUES/AN-T-4426-PROBLEM--spec-work-changed-source-in-the-wrong-worktree.md) | Active | Preflight and evidence | QA · Approved scope | Static + Fixture | Bind the assignment to one canonical checkout and path grant. Attempt a write and workspace setup in a sibling checkout. Refuse before effects in the wrong target. |
| [AN-T-4427](../../ISSUES/resolved/AN-T-4427-PROBLEM--public-run-returns-ndjson-to-a-json-caller.md) | Resolved | Formal Contract | QA · Behavior and effects | Generated | Call public Run from a JSON client, validate one JSON object and Result ID, then call Page. Exercise NDJSON only on its admitted streaming route. |
| [AN-T-4428](../../ISSUES/resolved/AN-T-4428-PROBLEM--full-project-archive-projection-refresh-exceeds-result-cap.md) | Resolved | Formal Solution | QA · Behavior and effects | Fixture | Archive on a full Project with more rows than the transport page cap. Assert all pages are consumed and the complete generation is published once. |
| [AN-T-4429](../../ISSUES/resolved/AN-T-4429-PROBLEM--foreign-project-status-transitions-fail-authority-admission.md) | Resolved | Model | QA · Generated controls | Generated + Fixture | Generate valid Status transitions for AN and a foreign Project. Resolve Framework fallback authority for both and refuse an unbound Status before effects. |
| [AN-T-4430](../../ISSUES/resolved/AN-T-4430-PROBLEM--a-64-mib-transport-ceiling-stopped-full-model-generation.md) | Resolved | Runtime | QA · Behavior and effects | Fixture | Run full generation with data exceeding the historical 64 MiB ceiling. Assert completeness within the current transport envelope without a partial publication. |
| [AN-T-4431](../../ISSUES/resolved/AN-T-4431-PROBLEM--c21-qualification-cited-an-obsolete-admission-pin.md) | Resolved | Spec bindings | QA · Exact authority | Static + Receipt | Resolve the C21 admission claim against the selected Project Model. Reject the archived pin as Current authority and run the originally cited cases against the intended revision. |
| [AN-T-4432](../../ISSUES/resolved/AN-T-4432-PROBLEM--rust-loader-admitted-conflicting-control-root-evidence.md) | Resolved | Preflight and evidence | QA · Behavior and effects | Generated | Supply conflicting canonical control-root evidence. Require explicit refusal before reading from or writing to the wrong Project. |
| [AN-T-4433](../../ISSUES/resolved/AN-T-4433-PROBLEM--rust-watcher-could-lose-linux-coverage.md) | Resolved | Runtime | QA · Behavior and effects | Fixture | Inject Linux root replacement and watcher queue overflow. Check the admitted reconciliation or failure outcome. Where reconciliation is declared, compare its result with a fresh capture. |
| [AN-T-4434](../../ISSUES/resolved/AN-T-4434-PROBLEM--rust-staging-retained-a-stale-directory-inventory.md) | Resolved | Formal Solution | QA · Behavior and effects | Fixture | Replace or remove a directory used by staged inventory. Assert the published inventory loses stale rows and agrees with fresh capture. |
| [AN-T-4435](../../ISSUES/resolved/AN-T-4435-PROBLEM--rust-staging-treated-symlinks-inconsistently.md) | Resolved | Formal Contract | QA · Behavior and effects | Generated + Fixture | Build symlink fixtures for capture and watch. Apply the same declared symlink policy to both and verify the resulting paths and diagnostics. |
| [AN-T-4436](../../ISSUES/resolved/AN-T-4436-PROBLEM--rust-accepted-malformed-headers-or-changed-yaml-interpretation.md) | Resolved | Model | QA · Behavior and effects | Generated | Generate malformed and typed YAML Header cases. Check Rust and Python against the declared admit/reject and normalized values, then compare both results. |
| [AN-T-4437](../../ISSUES/resolved/AN-T-4437-PROBLEM--draft-tool-admitted-a-retired-component-contract-template.md) | Resolved | Model | QA · Behavior and effects | Generated | Attempt to create and promote a retired standalone Contract template. Refuse those writes and verify historical revisions remain readable. |
| [AN-T-4438](../../ISSUES/resolved/AN-T-4438-PROBLEM--draft-creation-failed-after-a-full-project-scan.md) | Resolved | Formal Solution | QA · Behavior and effects | Fixture | Create a Draft in a full Project containing an unrelated ingestion error. Assert the expected outcome, bounded read scope, and no fallback full scan attributed to that error. |
| [AN-T-4439](../../ISSUES/resolved/AN-T-4439-PROBLEM--c117-query-history-did-not-survive-the-selected-restart-path.md) | Resolved | Formal Contract | QA · Behavior and effects | Fixture | Run, restart the selected route, and check the declared history guarantees through List, Fetch, and SQL. Exercise controlled expiry separately. |
| [AN-T-4440](../../ISSUES/resolved/AN-T-4440-PROBLEM--rest-tool-catalog-admitted-malformed-entries.md) | Resolved | Formal Contract | QA · Behavior and effects | Generated | Submit malformed Tool catalog entries derived from the schema. Reject them before exposure and admit a valid catalog. |
| [AN-T-4441](../../ISSUES/resolved/AN-T-4441-PROBLEM--rest-routing-expanded-a-tool-request-beyond-its-contract.md) | Resolved | Formal Contract | QA · Behavior and effects | Generated | Send a valid Tool request and capture dispatch arguments. Assert the downstream request preserves authorized fields and adds only declared routing context. |
| [AN-T-4442](../../ISSUES/resolved/AN-T-4442-PROBLEM--rest-response-accepted-a-mismatched-project-receipt.md) | Resolved | Formal Contract | QA · Behavior and effects | Generated | Return a receipt for another Project. Assert the route refuses success and does not attribute effects to the caller's Project. |
| [AN-T-4443](../../ISSUES/resolved/AN-T-4443-PROBLEM--rest-catalog-and-governing-spec-drifted.md) | Resolved | Formal Contract | QA · Exact authority | Static + Generated | Derive the admitted Tool catalog from the governing Spec. Compare both REST and MCP catalogs, including missing and extra entry controls. |
| [AN-T-4444](../../ISSUES/resolved/AN-T-4444-PROBLEM--c59-status-authority-invalidates-a-valid-publication-receipt.md) | Resolved | Formal Solution | QA · Behavior and effects | Lean + Fixture | Pin the compiler candidate to the durable publication receipt. Change ambient Framework Status metadata and assert the unchanged exact receipt still binds. Reject an actual generation mismatch. |
| [AN-T-4445](../../ISSUES/resolved/AN-T-4445-PROBLEM--relay-test-callback-signature-fixed.md) | Resolved | Static | QA · Behavior and effects / SWE · Registered signatures | Static + Fixture | Check the registered relay callback's required arguments against the bound caller. Exercise both the default call and the explicitly supplied full flag. |
| [AN-T-4446](../../ISSUES/resolved/AN-T-4446-PROBLEM--compiled-model-reuse-ignored-compiler-changes.md) | Resolved | Formal Solution | QA · Behavior and effects | Static + Generated | Change the compiler while holding Model inputs fixed. Require a cache miss. Repeat unchanged inputs to verify accepted reuse. |
| [AN-T-4447](../../ISSUES/resolved/AN-T-4447-PROBLEM--a-child-default-could-override-an-inherited-fixed-model-value.md) | Resolved | Model | QA · Generated controls | Lean + Generated | Compile a descendant default that conflicts with an inherited fixed value. Verify the refusal. Generate per-class override controls only after the Model declares the permitted cases. |
| [AN-T-4448](../../ISSUES/resolved/AN-T-4448-PROBLEM--incompatible-prebuilt-model-could-block-startup.md) | Resolved | Formal Solution | QA · Behavior and effects | Generated + Fixture | Start with an incompatible prebuilt Model. Treat it as a cache miss and compile from admitted inputs. Require an explicit failure if compilation itself fails. |
| [AN-T-4449](../../ISSUES/resolved/AN-T-4449-PROBLEM--startup-timing-hid-structured-model-diagnostics.md) | Resolved | Formal Solution | QA · Behavior and effects | Generated | Enable startup timing output and inject a Model build error. Assert the same structured compiler diagnostic reaches the caller with and without timings. |
| [AN-T-4450](../../ISSUES/resolved/AN-T-4450-PROBLEM--atom-read-failure-can-clear-an-older-parse-issue.md) | Resolved | Formal Solution | QA · Behavior and effects | Generated | Record a parse issue, then inject a read error on the same path. Keep the parse issue until successful recheck or confirmed removal. |
| [AN-T-4451](../../ISSUES/resolved/AN-T-4451-PROBLEM--late-model-rebuild-failure-left-no-runtime-diagnostic.md) | Resolved | Formal Solution | QA · Behavior and effects | Lean + Fixture | Fail a late rebuild step. Assert the previous generation stays visible through native transaction abort and the failed invocation emits a readable diagnostic. |
| [AN-T-4452](../../ISSUES/resolved/AN-T-4452-PROBLEM--console-browser-gate-waited-for-obsolete-behavior.md) | Resolved | Formal Solution | QA · Behavior and effects | Generated + Fixture | Derive the browser outcome from the admitted Summary-edit transition. Run the packaged Draft-edit case and an actual forbidden edit rather than wait for a retired refusal. |
| [AN-T-4453](../../ISSUES/resolved/AN-T-4453-PROBLEM--a-ds-store-change-stopped-an-image-rebuild.md) | Resolved | Preflight and evidence | QA · Candidate qualification | Static + Fixture | Add .DS_Store to the build context. Assert it is excluded or removed according to the existing build policy, and the relevant context and image build still qualify. |
| [AN-T-4454](../../ISSUES/resolved/AN-T-4454-PROBLEM--packaged-canary-missed-the-production-docker-health-failure.md) | Resolved | Preflight and evidence | QA · Candidate qualification | Fixture | Pass the MCP canary but fail the actual Docker health probe. Assert packaged qualification refuses cutover and retains the failed probe result. |
| [AN-T-4455](../../ISSUES/resolved/AN-T-4455-PROBLEM--stopped-container-made-local-release-port-ownership-ambiguous.md) | Resolved | Preflight and evidence | QA · Candidate qualification | Generated + Fixture | Supply a running owner and a stopped stale container. Assert only the running owner for the selected Project and port is eligible for cutover. |
| [AN-T-4456](../../ISSUES/resolved/AN-T-4456-PROBLEM--candidate-used-a-shorter-startup-deadline-than-production.md) | Resolved | Preflight and evidence | QA · Candidate qualification / SWE · Configured timeouts | Static + Fixture | Compare selected startup settings against the release profile. Exercise a slow but successful startup without the retired fixed overall cap when deadlines are disabled. |
| [AN-T-4457](../../ISSUES/resolved/AN-T-4457-PROBLEM--strict-settings-migration-changed-invalid-logging-input-behavior.md) | Resolved | Formal Contract | QA · Behavior and effects | Generated | Replay malformed logging settings through the selected settings loader. Assert the governing validation error remains observable through the migration. |
| [AN-T-4458](../../ISSUES/resolved/AN-T-4458-PROBLEM--boundary-reader-used-the-obsolete-nested-tool-api-path.md) | Resolved | Spec bindings | QA · Exact authority | Static + Generated | Resolve the admitted flat Tool API Boundary path. Compare the reader's normalized result and reject the obsolete nested path as the current declaration. |
| [AN-T-4459](../../ISSUES/resolved/AN-T-4459-PROBLEM--live-model-fixtures-broke-two-schema-tests.md) | Resolved | Preflight and evidence | QA · Generated controls | Generated + Fixture | Pin the live Model fixture and require both schema tests to execute through the current and comparison compilers. Fail for a malformed schema fixture. |
| [AN-T-4460](../../ISSUES/resolved/AN-T-4460-PROBLEM--tool-api-verifier-missed-delivery-on-an-unlabeled-success-branch.md) | Resolved | Formal Solution | QA · Behavior and effects | Lean + Generated | On AN-S-5301@3-draft and AN-S-5186@9-draft, remove only reply delivery from one success path. Keep dispatch and the reported success terminal. Reject that terminal with and without a branch label. Observe the reply at the caller-facing HTTP boundary. |
| [AN-T-4461](../../ISSUES/resolved/AN-T-4461-PROBLEM--active-model-lean-check-exceeded-120-seconds.md) | Resolved | Runtime | QA · Operational profile | Generated + Fixture | Verify the same Model propositions and negative control after proof optimization. Record Lean performance on the representative corpus under the admitted runner settings. |
| [AN-T-4462](../../ISSUES/resolved/AN-T-4462-PROBLEM--offline-receipt-checker-accepted-matching-but-incorrect-result-values.md) | Resolved | Preflight and evidence | QA · Receipt checks | Generated | Feed two identical but incorrect Result snapshots to the checker. Assert both must satisfy the independent expected predicate before parity can pass. |
| [AN-T-4463](../../ISSUES/resolved/AN-T-4463-PROBLEM--offline-rebuild-checker-accepted-a-baseline-read-after-dispatch.md) | Resolved | Preflight and evidence | QA · Receipt checks | Generated | Create a rebuild receipt where the first baseline Page read occurs after dispatch. Require the comparator to reject that ordering. |
| [AN-T-4464](../../ISSUES/resolved/AN-T-4464-PROBLEM--offline-receipt-checker-accepted-an-unrelated-http-error.md) | Resolved | Preflight and evidence | QA · Receipt checks | Generated | Send an unrelated HTTP 400 alongside the expected service error case. Require exact endpoint, error identity, and required outcome fields. |
| [AN-T-4465](../../ISSUES/resolved/AN-T-4465-PROBLEM--offline-receipt-checker-accepted-the-wrong-project-route.md) | Resolved | Preflight and evidence | QA · Receipt checks | Generated | Use a matching payload from the wrong Project route. Require exact Project and endpoint identity before comparing payload. |
| [AN-T-4466](../../ISSUES/resolved/AN-T-4466-PROBLEM--token-savings-were-attributed-to-import-cleanup-without-a-matched-task.md) | Resolved | Preflight and evidence | QA · Receipt checks | Receipt | Allow a token-savings claim only for paired runs with the same task, acceptance criteria, selected model, and recorded usage. Reject the unmatched comparison. |
| [AN-T-4467](../../ISSUES/resolved/AN-T-4467-PROBLEM--a-qualification-receipt-cited-the-wrong-concurrent-workbench-test.md) | Resolved | Preflight and evidence | QA · Receipt checks | Receipt | Compare the cited Workbench test selector and build with the recorded execution. A successful but different selector fails receipt validation. |
| [AN-T-4468](../../ISSUES/resolved/AN-T-4468-PROBLEM--ignored-build-output-blocks-c63-input-gate.md) | Resolved | Preflight and evidence | QA · Candidate qualification | Static + Fixture | Include an ignored build output directory in a clean Git checkout. Enumerate effective build and gate inputs and refuse or exclude it according to the declared inputs. |
| [AN-T-4469](../../ISSUES/resolved/AN-T-4469-PROBLEM--local-release-qualified-an-isolated-port-instead-of-the-requested-project.md) | Resolved | Preflight and evidence | QA · Candidate qualification | Receipt + Fixture | Qualify an isolated port while the requested Project still serves the old image. Reject success until the requested Project, port, and image match the actual deployment. |
| [AN-T-4470](../../ISSUES/resolved/AN-T-4470-PROBLEM--db-server-work-expanded-into-result-lifecycle-after-a-query-only-direction.md) | Resolved | Preflight and evidence | QA · Approved scope | Static + Receipt | Compare delegated operations and actual effects with the query-only DB Server grant. Require approval before Result lifecycle work enters the assignment. |
| [AN-T-4471](../../ISSUES/resolved/AN-T-4471-PROBLEM--engine-runtime-draft-contained-rejected-reference-footer.md) | Resolved | Preflight and evidence | QA · Approved scope | Static + Receipt | Compare the Draft diff with accepted section and reference edits. The reproduced footer addition must fail when it falls outside the approved change set. |
| [AN-T-4472](../../ISSUES/resolved/AN-T-4472-PROBLEM--mvp-spec-added-an-unrequested-single-database-restriction.md) | Resolved | Spec bindings | QA · Behavior and effects | Generated + Receipt | Replay the authorized two-database case when that Project mode admits it. Reject an unapproved single-database constraint in the Draft. Keep Current and C115 authority separate. |
| [AN-T-4473](../../ISSUES/resolved/AN-T-4473-PROBLEM--allocation-guarantee-was-written-to-prose-instead-of-the-formal-solution.md) | Resolved | Formal Solution | QA · Exact authority | Static + Generated | Require the allocation claim in the owning formal Solution and validate its bound operation. A prose-only statement fails verification coverage. |
| [AN-T-4474](../../ISSUES/resolved/AN-T-4474-PROBLEM--fixed-seed-contradicted-fresh-random-request.md) | Resolved | Runtime | QA · Receipt checks | Generated | Run the default generator with distinct supplied entropy and verify it consumes that entropy. Check deterministic replay with a recorded seed and require each replay to score the declared cases. |
