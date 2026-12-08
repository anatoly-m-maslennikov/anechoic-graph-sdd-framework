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
state:
  status: archived
  version: 5
  updated_at: '2026-12-03T01:24:49.808583+00:00'
---
## Summary

Engine Studio formal spec refinement

## Objective

Refine the formal specification for Engine Studio (C14). Make ownership, Component boundaries, Contracts, and Solutions clear and consistent for Beta Atom Lifecycle Tools.

Reduce overhead from repeated imports, duplicate runtime objects, and repeated capture encoding or copying across process boundaries. Evaluate process placement against resource use and isolation.

## Scope

Review C111 Atom Lifecycle Tools (Beta) only. Include its two Tools and two file Adapters and compare their boundaries with the governing caller and database declarations. Preserve the findings from the earlier C16 review as separate work.

Use published Spec Atoms, current Drafts, formal models, declared relationships, and recorded Operator decisions. Do not read implementation source, tests, build files, or runtime traces. Exclude obsolete Components. Consult historical Spec revisions only to resolve lineage and exact references. Keep accepted Specs and proposed Drafts distinct.

## Review order

1. Review one root Component under Programmatic (C15) at a time. Finish its top-down review before moving to the next root.
   - Start with the root. Compare its boundaries, Contract, and Solution. Check exact links and record gaps, conflicts, overlap, and ambiguity.
   - Apply the same checks to each subcomponent and Component Seed. Check each against its parent and related declarations for missing or overlapping responsibilities.
   - State all requirements in supported formal claims. Keep required carrier fields. Use substantive prose only in Semantics sections, and keep those explanations very short. Explain the meaning of the formal claims without restating them or adding requirements. Remove obsolete, duplicate, and other substantive prose.
2. After the individual reviews, compare the Programmatic root Components against each other. Check ownership, imports and exports, calls, grants, and shared state for gaps, overlap, conflicts, and ambiguity.

For C111, compare the admitted C45 and C66 callers, C112 and C115 read scope, and the retained Current C116 compatibility path. MCP remains mediated by the HTTP API.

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

Record the C111 review, its Tool and Adapter coverage, Seed inventory, and relevant cross-Component boundary comparison. Record the Lean result, pass count, exact governing Specs, and any remaining Tickets. Check that Spec prose occurs only in Semantics and briefly explains the formal claims. Publish reviewed revisions through the Atom lifecycle.

## Progress

The C111 Manifest AN-S-5250@2, its Solution AN-S-5254@2, and governing AN-S-1604@42 and AN-S-1846@8 are Ready in amm/dev-primary. The Solution answers the exact Ready Manifest. Lean accepted 45 theorems in the two Spec fences and 10 checks across the governing and prospective caller controls.

AN-T-4225 is Done. AN-T-4223, AN-T-4224 and AN-T-4226 retain active binding, accepted caller authority and governing-spec reconciliation. C116 must retain its named Current entries until C45 proves the equivalent Current Status authority on the accepted successor. Preserve C45 selected completion and declare the two in-process C66 calls on that successor.
