---
atom_family: TKT
atom_id: AN-T-4499
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
state:
  status: active
  version: 1
  updated_at: '2026-12-08T23:30:47.245421+00:00'
---

## Summary

Project operations optimizations for token saving

## Objective

Reduce the source, logs, and intermediate results AI Agents need to read when
they work on a Ticket, edit code, verify the change, and qualify a release.

Reuse the Realization Graph, Spec Bindings, language services, QA reports, and
Release receipts. Keep full evidence available by reference.

## Definition of Done

Pilot the operations on paired runs of the same Ticket and baseline. Compare
input, cached input, output, and tool calls with the same model and acceptance
checks. Retain failed runs and unresolved references. Release qualification
still uses all required gates for the exact candidate.

Measure end-to-end token savings from Workbench context and Component
moves on matched Project tasks. Report each workflow separately.

## Evidence

The completed tools are on `amm/dev` at `5120b566fd` and its parents.
QA and Local Release return compact results with full log paths.
Workbench returns Ticket context and changed-path review evidence.
The Component move tool produces a reviewable patch for a pinned commit.

The historical QA and Release move replay applied 571 file moves and
70 reference edits. It reused the reviewed Manifest revisions and the
separate Runtime Settings package move. The compiled Structure matched
the accepted layer order. C27 and C223 passed Code Access.

Native MCP stdio verified both query templates. The paired synthetic QA
trial used 1,323 fewer input tokens with the same accepted result and one
tool call per mode. Release gate selection and candidate checks were
verified in the focused suite. This Epic did not deploy a release.
