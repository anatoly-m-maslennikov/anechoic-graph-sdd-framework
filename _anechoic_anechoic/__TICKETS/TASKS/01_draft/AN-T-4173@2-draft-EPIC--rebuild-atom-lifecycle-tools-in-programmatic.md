---
atom_family: TKT
atom_id: AN-T-4173
container:
  component: C15
priority: 2
context:
  template: task
  label: Epic
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4173@1
state:
  status: draft
  version: 2
  updated_at: '2026-12-01T13:42:42+00:00'
---
## Summary

Rebuild Atom Lifecycle Tools in Programmatic

## Outcome

Deliver L2 Create Update Atom and L2 Change Atom Status under `PROGRAMMATIC/Artifacts Lifecycle Tools`. Use the two L1 file Adapters and the Programmatic L0 Database Read-only Library. Reserve empty L0 groups for Spec_bind and Component Lifecycle Tools.

## Follow-up delivery order

1. AN-T-4198 · Declare formal Atom lifecycle schemas and transitions.
2. AN-T-4199 · Compile and publish the Atom lifecycle Model.

Complete these two Tasks before adapting the lifecycle Tools to consume
the published rules.

## Delivery order

1. Review and finalize Spec Proposal AN-T-4172 against the Operator's input and check consistency across the affected Specs.
2. Draft the owning Component Manifests with Boundaries and Contracts.
3. Write the Solution with the Operator's exact lifecycle rules. Cross-check it against the proposal, Manifests, and Contracts.
4. Implement the Adapters and Tools. Verify behavior, file effects, import boundaries, and timing in both read modes.
5. Wire the verified Tools into the backend. Verify the public lifecycle paths and the Ticket Status migration.

## Completion Evidence

AN-T-4174 through AN-T-4178 record the proposal, Manifest Drafts, Solution, implementation, and integration. The current Backend and the C91 Backend route lifecycle commands to the new Tools. The Tools open their Adapters directly. The L0 DB Adapter reads from the existing Kernel. Each Tool verifies its file effects before returning a receipt.

## Ticket Asset Model coverage

The published Model provides a compiled Work Report subtype. Analysis Report, Work Log, and Spec Proposal still use the native Ticket Asset compatibility rules with the admitted base Ticket fields. AN-S-3199 separately defines Spec Proposal naming and placement.

The direct Tools prefer compiled subtype rules. The fallback covers only the established Task, Issue, and Ticket Asset forms. New Ticket templates require Model admission. Follow-up Model work should publish subtype rules for the remaining Ticket Assets.
