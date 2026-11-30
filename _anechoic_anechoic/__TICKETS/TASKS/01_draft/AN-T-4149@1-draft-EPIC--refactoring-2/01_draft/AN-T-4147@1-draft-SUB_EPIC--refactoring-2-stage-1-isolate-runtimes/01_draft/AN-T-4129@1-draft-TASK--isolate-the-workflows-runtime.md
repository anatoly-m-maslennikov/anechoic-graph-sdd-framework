---
atom_family: TKT
atom_id: AN-T-4129
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the Workflows Runtime

## Work

Isolate C33 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep workflow execution and results available through a declared
interface. Exercise one existing workflow across Runtimes.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Realization inventory

C33 is a reserved Layer 2, peer-closed group. The Studio ownership
inventory has no executable paths for C33. Its Manifest declares
zero process entry points and zero runtime state.

C18 owns logical Tool policy and independent Atom Action sequencing.
The existing Atom Lifecycle interface uses the C31 worker over the
Kernel's JSON Lines process contract. AN-S-3056@73 declares the
native lifecycle interface.

In a temporary Project, the real MCP Backend created a SPEC Draft,
finalized it to Ready, and activated it through the Kernel and C31
worker. The focused process test also verified publication in the
projection, stale Model pin rejection, and handling of a lost
worker response. Both focused tests passed.
