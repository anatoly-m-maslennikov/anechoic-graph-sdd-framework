---
atom_family: TKT
atom_id: AN-T-4494
container:
  atom: AN-T-4321
priority: 2
context:
  template: spec_proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T18:30:49.526036+00:00'
---

## Summary

Define spec admission and verification rules for audited Problems

## Proposed Spec

Design for [AN-T-4476](../../../../../ASSETS/01_draft/AN-T-4476@1-draft-SPEC_PROPOSAL--prevent-audited-problems-with-formal-spec-and-generated-checks.md).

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
