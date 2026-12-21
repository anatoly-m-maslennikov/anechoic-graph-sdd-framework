---
atom_family: TKT
atom_id: AN-T-4518
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
relations:
  IS_BLOCKED_BY:
    - AN-T-4517
state:
  status: draft
  version: 1
  updated_at: '2026-12-21T07:30:55Z'
---

## Summary

Deliver the v0.6 Stage 3 Studio tools and Console

## Task

Complete the deferred Programmatic Beta Studio scope on top of the
accepted [Stage 2 Realization Graph](AN-T-4517@1-draft-EPIC--deliver-the-v0-6-stage-2-realization-graph.md). Review each
slice against the Model, Structure, Formal Spec, and realized code before
implementation.

## Decomposition

1. Deliver automatic Spec–Realization conformance publication through
   C216. Bind each report to the applicable Formal Spec and Realization
   basis. Preserve unverified findings and the source locations needed
   to reproduce them.
2. Deliver the C219 Component Lifecycle Tools and C220 Spec Bind
   Lifecycle Tools. Review their declared file changes and published
   readback. Select any Backend or MCP exposure explicitly.
3. Deliver C208 IWE Console and its C221 Backend services. Qualify the
   declared Run, Page, Workspace, and Bookmark behavior. Verify that
   ending a session clears its Workspace and preserves other sessions,
   other Projects, and Bookmarks.
4. Review other deferred Drafts individually before admission. Record
   scope and acceptance for any additional Runtime or Console features
   selected for delivery.

## Definition of Done

- The admitted Studio slices have checked declarations, source bindings,
  and disposable Project runs that confirm their results and effects.
- The conformance publication covers its pinned input basis. The
  editing tools confirm the saved file changes and published state. The
  Console verifies Workspace lifetime and Bookmark persistence.
- The Stage 1 and Stage 2 acceptance paths still pass.
