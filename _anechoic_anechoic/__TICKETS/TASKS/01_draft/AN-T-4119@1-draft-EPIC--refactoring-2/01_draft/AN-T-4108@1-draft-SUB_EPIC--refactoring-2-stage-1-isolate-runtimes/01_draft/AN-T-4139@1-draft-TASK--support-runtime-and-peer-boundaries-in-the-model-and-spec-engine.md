---
atom_family: TKT
atom_id: AN-T-4139
container:
  atom: AN-T-4108
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T14:13:25+00:00'
---

## Summary

Support Runtime and peer boundaries in the Model and Spec Engine

## Work

Apply the reviewed C9 Model declarations for Component layers,
peer-open and peer-closed access, and Runtime Components. A Feature
has local rank L0. Runtime status is independent of the Component's
import rank.

Extend C75 Spec Engine and its Manifest readers to validate those
declarations. Resolve the Runtime that hosts each Component, the
Runtime entry point, and its separate call rank and peer policy.
Validate each Runtime's named interfaces and declared state ownership.

Migrate the existing Programmatic Component Manifests in their
canonical locations. Use one Runtime per executable root Component,
with separate worker Runtimes for the non-adapter Tool Components.
Record which Runtime hosts each nested Component and each adapter.

Use the declared ownership to check realized imports and to validate
call edges once the Call Graph supplies them.
Reject implementation imports across Runtime boundaries. Check
that peer-closed callers reach only lower-ranked siblings and that
peer-open callers can reach same-rank siblings through declared
Code Access or call contracts. Report violations with source evidence.

Use the C50 Model Generator review path for the changed Component
Manifest constraint.

## Definition of Done

- The reviewed Model compiles and Studio admits the new fields.
  Migrated Manifests resolve to their intended hosts, layers and peer
  policies. Manifests outside the migration retain their admitted defaults.
- Tests cover L0 Features, Runtime ownership, and independent
  import and call ranks. They exercise allowed and forbidden edges,
  including cross-Runtime imports and peer-closed sibling calls.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
