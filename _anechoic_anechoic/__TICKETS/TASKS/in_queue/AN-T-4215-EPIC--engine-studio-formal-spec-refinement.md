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
state:
  status: in_queue
  version: 2
  updated_at: '2026-12-02T22:53:20.010602+00:00'
---
## Summary

Engine Studio formal spec refinement

## Objective

Refine the formal specification for Engine Studio (C14). Make ownership, Component boundaries, Contracts, and Solutions clear and consistent across the current Programmatic design.

## Scope

Use published Spec Atoms, current Drafts, formal models, declared relationships, and recorded Operator decisions. Do not read implementation source, tests, build files, or runtime traces. Exclude obsolete Components. Consult historical Spec revisions only to resolve lineage and exact references. Keep accepted Specs and proposed Drafts distinct.

## Review order

1. Review one root Component under Programmatic (C15) at a time. Finish its top-down review before moving to the next root.
   - Start with the root. Compare its boundaries, Contract, and Solution. Check exact links and record gaps, conflicts, overlap, and ambiguity.
   - Apply the same checks to each subcomponent and Component Seed. Check each against its parent and related declarations for missing or overlapping responsibilities.
   - State all requirements in supported formal claims. Keep required carrier fields. Use substantive prose only in Semantics sections, and keep those explanations very short. Explain the meaning of the formal claims without restating them or adding requirements. Remove obsolete, duplicate, and other substantive prose.
2. After the individual reviews, compare the Programmatic root Components against each other. Check ownership, imports and exports, calls, grants, and shared state for gaps, overlap, conflicts, and ambiguity.

Check the declared boundaries for Studio Ingress, HTTP API, MCP, the shared coordinator, and each Project Backend. MCP uses the HTTP API. Check the proposed DB Server and adapter Specs against the approved passive server, separate RO and RW interfaces, explicit adapter entry points, and grants per caller and operation.

## Review cycle

For each root and for the cross-root review, follow this order on every pass:

1. Review the Specs.
2. Review with Lean using formal claims and Spec inputs.
3. Review against the Operator’s input. Do only a quick, cheap search for relevant prior input. If the Operator’s intention is still unclear, ask a focused question before fixing the disputed point.
4. Fix confirmed findings in the Specs.

Stop when a review pass finds zero bugs or after 10 passes, whichever comes first. Record any open findings at the pass limit. Create a Ticket or issue for each actionable question, bug, gap, conflict, overlap, or ambiguity. Cite the exact Specs and affected Components or Seeds.

## Done when

Every in-scope root, its subcomponents, and its Seeds have a recorded review outcome. The cross-root review is complete. Record the Lean result, pass count, exact governing Specs, and any remaining Tickets. Check that Spec prose occurs only in Semantics and briefly explains the formal claims. Publish reviewed revisions through the Atom lifecycle.