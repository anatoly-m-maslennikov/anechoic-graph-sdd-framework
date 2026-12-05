---
atom_family: TKT
atom_id: AN-T-4215
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4215@1
  - AN-T-4215@2
  - AN-T-4215@3
  - AN-T-4215@4
  - AN-T-4215@5
  - AN-T-4215@6
  - AN-T-4215@7
state:
  status: archived
  version: 8
  updated_at: '2026-12-04T00:00:09.327927+00:00'
---
## Summary

Engine Studio formal spec refinement

## Objective

Refine the formal specification for Engine Studio (C14). Make ownership, Component boundaries, Contracts, and Solutions clear and consistent. Give C111 Atom Lifecycle Tools (Beta) adoption priority. Continue the other Programmatic Component reviews while the accepted cutover is pending.

Reduce overhead from repeated imports, duplicate runtime objects, and repeated capture encoding or copying across process boundaries. Evaluate process placement against resource use and isolation.

## Scope

Complete C111 adoption on the accepted authority. Cover both Tools and both file Adapters, including the governing caller and database declarations. Resolve the open C111 findings and record the exact adoption evidence. Preserve the ordered Stage 2 gates.

Review the remaining actual Programmatic root Components, their subcomponents, and their Component Seeds. Preserve the findings from the earlier C16 review and check which still apply.

Use published Spec Atoms, current Drafts, formal models, declared relationships, and recorded Operator decisions. Exclude obsolete Components. Consult historical revisions for lineage and exact references. Keep accepted Specs and proposed Drafts distinct.

Keep the regular Epic review Spec-only. Use the separately approved C115 source comparison on the exact pinned candidate. Obtain implementation inventories and routed results through published catalogs or the owning verification work. Preserve the ordered Stage 2 gates.

## Review order

1. Finish the C111 review and adoption, including its governing Component declarations. Continue independent Spec reviews while the ordered cutover is pending.
2. Review one remaining root Component under Programmatic (C15) at a time. Finish its top-down review before moving to the next root.
   - Start with the root. Compare its Boundaries, API Contract, and Solution. Check exact links and record gaps, conflicts, overlap, and ambiguity.
   - Apply the same checks to each subcomponent and Component Seed. Check each against its parent and related declarations for missing or overlapping responsibilities.
   - State all requirements in supported formal claims. Keep required carrier fields. Use short Semantics sections to explain the formal claims. Use short Purpose sections in Endpoint Atoms. Remove obsolete and duplicate prose.
3. After the individual reviews, compare the Programmatic root Components against each other. Check ownership, imports and exports, calls, grants, and shared state for gaps, overlap, conflicts, and ambiguity.

For C111, compare the admitted C45 and C66 callers, C112 and C115 read scope, and the retained Current C116 compatibility path. MCP remains mediated by the HTTP API.

## Component Spec

- **Identity** identifies the Component. **Purpose** briefly explains why it exists.
- **Boundaries** declares ownership, caller and dependency access, Runtime scope, and aggregate RAM, disk, and CPU budgets. Give each access grant one definition. Bind resource budgets to the owning Runtime and a defined workload.
- **API Contract** references the Component's API Endpoints. Declare the inputs, guarantees, and failure outcomes of admitted operations. Each operation references its access rule in Boundaries.
- **Solution** declares how the Component satisfies its API Contract, including the subcomponent APIs it uses.

## API Endpoints and Entry Manifests

An API Endpoint is a named contract exposed by its owning Component to declared consumers. Its binding can be HTTP, an in-process import, or another declared mechanism. An endpoint may have child endpoints. Adding children preserves the existing endpoint's name and contract.

The Component owns its exposed endpoints. When it delegates an endpoint to a subcomponent, the endpoint represents that subcomponent's whole API Contract at the parent boundary. The subcomponent expands the contract into its own endpoints. Reference the shared contract from both boundaries. Keep private steps in the owning Solution.

Use the Entry Manifest template for each API Endpoint. Keep closely related operations together when they share a mechanism. Declare each exposed operation's exact name and signature and reference its Boundary access rule. Reference each Entry Manifest from the owning Component Spec.

Target 10 endpoints per Component. The maximum is 15. Count each subcomponent's endpoints separately.

Use only the endpoint name in Summary, for example `rebuild_basis`.

Use Seed as a kind under the same template. A Seed exposed to a declared consumer is an API Endpoint of its owner. Preserve each Seed's owner, lifecycle, access, and state rules in its formal declarations.

- **Identity** is formal. Declare the owning Component, local name, and entry kind.
- **Purpose** is short prose. Explain why the entry exists.
- **Contract declaration** is formal. State the inputs, guarantees, and failure behavior.
- **Solution declaration** is formal. Define how to satisfy the Contract and bind any required observations to their sources.

Shared policies define how to check each kind of entry. Apply the template first to DB Kernel (Beta), C115. C115 owns the scoped database query and transaction interfaces. C45 coordinates publication, and C111 owns Atom lifecycle decisions. Keep the Stage 2 authority and acceptance order in force.

For the C115 pilot, author the formal declarations and proof obligations in Lean. Keep Purpose short prose. Use the same Lean contracts for Rust, Python, and TypeScript. Bind each implementation to the contract with explicit source and runtime evidence. Track native Spec compiler admission in AN-T-4238.

## Lean authoring and the Model

Author new formal declarations in Lean, starting with the C115 pilot. Define Atom families, Forms, Roles, status domains, Relations, containment, lifecycle rules and Entry Manifest structure in a typed Lean Model. Validate Project Atoms and settings against that Model.

Use one small Lean Spec library for shared types and constructors. Include Endpoint, Request, Outcome, Grant, Transition and Invariant. Use ordinary Lean declarations first. Add shared notation where it makes a recurring declaration easier to read.

Use AN-T-4238 for native admission and Model registration. Pin the source Atoms, their import closure, the toolchain and the verified snapshot. Runtime consumers use the generated Model and contract data from that same Lean source. Existing admitted Python claim forms stay on their current compiler path until migrated.

Treat one formal Lean Atom as a code unit. Target **20 authored formal statements** and cap each Atom at **25**. Count each declaration, proof, example or independently named formal rule once. Exclude imports, comments and generated output. Split larger Atoms by ownership or responsibility. Compile the exact linked revisions together for Component and cross-root checks.

## Formal completeness and consistency

- Compare the declared Endpoint inventory with independent evidence of exposed bindings in each admitted profile. Check both directions for missing or extra entries. Check qualified Identity, owner, route or symbol, grant, request fields and types, defaults, reply variants, and relevant versions.
- Require each admitted input and starting state to have a declared outcome. Where rules overlap, prove compatible guarantees or declare the permitted alternatives. Give each claimed reachable case a witness. Require a proof for a case excluded as unreachable.
- Check exact references, recipient scope and coherent state effects across Component boundaries. Compile against the governing Model and pinned dependencies. Record missing or unverifiable evidence as an open finding.
- Carry the exact Spec and implementation reference in each verification receipt. Keep Lean proof results, independent binding evidence and actual routed conformance results visible. Verify the result and relevant state effects through the real admitted route.

## Generated functional tests

Declare named cases with a starting state, input constraints, expected reply and observable state change. Bind each case to a fixture that establishes its starting state and to the observations that verify its effect. Include success, refusal, partial outcomes and applicable effect uncertainty.

Use reusable generators for ordinary, boundary and invalid inputs. Generate transition sequences from the Lean rules where state matters. Use the existing implementation runners for the real calls and retain the exact case IDs and receipts. Register an explicit case where a generic generator cannot establish the required condition.

Measure full functional coverage against all declared reachable outcomes, transitions and boundary cases. Require passing routed evidence for each reachable case and a Lean proof for each case excluded as unreachable. Use Lean proofs for guarantees over unbounded inputs. Keep absent observations and untested cases open.

Start with C115 under AN-T-4238 and AN-T-4239. Use the agreed View Remove cleanup outcome in AN-T-4247 as a stateful control. Preserve the existing C115 authority, fixture scope, Stage 2 order and AN-T-4190 acceptance gates.

## Backend and MCP Tool catalogs

C45 owns Tool admission and dispatch. C116 serves the Backend catalog and
invocation API. C21 discovers and calls Tools through C116.

Update the C45, C116 and C21 formal Specs to describe only Tools that the
accepted Backend actually registers and exposes for the applicable Project
and mode. Use the published Backend catalog and MCP discovery as evidence.
Bind each declared Tool to its exact public name, supported operation,
request and result contract, and exposure conditions. Include only the
Backend entries admitted for MCP in the MCP catalog.

Remove stale, retired and planned Tools from the current formal catalog.
Keep internal interfaces and file or database Adapters private. For the
C111 cutover, the Atom lifecycle catalog contains Create Update Atom and
Change Atom Status. Record the retirement of dedicated Subject lookup
under AN-T-4228. Record Current compatibility entries against the exact
accepted catalog until their ordered retirement.

## Overhead and data ownership

- Give each expensive runtime object a named owner. Share one immutable Model, Structure, and Template snapshot per admitted Project generation where callers can share a host. Plan C45 Backend and C66 Orchestrator around that shared state. Keep HTTP API and MCP transport state small.
- Keep the Project watcher and capture loop alive. Reuse the captured input across staging and compilation by passing a pinned reference or streaming bounded data. Recompile affected Model, Structure, and Template artifacts when their governing inputs change.
- Keep staging admission and projection publication with C45. Let C115 perform named relational transformations over admitted data to produce MRT and retain Results. Use file and catalog Adapters for passive C111 requests.
- Justify process boundaries by the memory, startup, copying, or isolation cost they address. Record a later qualification workload for warm idle memory, peak rebuild memory, bytes copied, and request latency. Keep performance runs separate from this Spec review.

## Review cycle

For each root and for the cross-root review, follow this order on every pass:

1. Review the Specs.
2. Review with Lean using formal claims and Spec inputs.
3. Review against the Operator’s input. Do only a quick, cheap search for relevant prior input. If the Operator’s intention is still unclear, ask a focused question before fixing the disputed point.
4. Fix confirmed findings in the Specs.

Stop when a review pass finds zero bugs or after 10 passes, whichever comes first. Record any open findings at the pass limit. Create a Ticket or issue for each actionable question, bug, gap, conflict, overlap, or ambiguity. Cite the exact Specs and affected Components or Seeds.

## Done when

Adopt the reviewed C111 pair and close its remaining findings on the accepted authority. Record both Tools, both file Adapters, the Seed inventory, and the caller and database boundaries.

Verify the formal Backend and MCP Tool lists against the exact accepted catalogs. Record the candidate, Project, mode, Tool names and schema checks. Resolve missing or stale declarations and verify that MCP sends each exposed Tool to its admitted Backend operation.

Complete the individual Component reviews and the cross-root comparison. Record the exact Specs, Lean results, pass counts, and any remaining Tickets in the worklog. Keep explanations short in Semantics and Component Entry Purpose. Publish the reviewed revisions through the Atom lifecycle.

Record native Lean admission and the verified Model snapshot. Verify the authored statement cap, the two-way Endpoint inventory, complete input and reply declarations, and the conflict and reachability proofs for each reviewed Component.

For the C115 pilot, retain a generated case inventory and match each reachable case with real routed evidence. Record proof-only obligations and open cases explicitly. Extend the same coverage rules to other reviewed Components after the pilot is verified.

## Progress

The C111 Manifest AN-S-5250@2, its Solution AN-S-5254@2, and governing AN-S-1604@42 and AN-S-1846@8 are Ready in amm/dev-primary. The Solution answers the exact Ready Manifest. Lean accepted 45 theorems in the two Spec fences and 10 checks across the governing and prospective caller controls.

AN-T-4225 is Done. AN-T-4223, AN-T-4224 and AN-T-4226 retain active binding, accepted caller authority and governing-spec reconciliation. C116 must retain its named Current entries until C45 proves the equivalent Current Status authority on the accepted successor. Preserve C45 selected completion and declare the two in-process C66 calls on that successor.
