---
atom_family: TKT
atom_id: AN-T-4119
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T14:13:25+00:00'
---

## Summary

Refactoring 2

## Objective

Refactor Studio's Programmatic Components in stages. Give each Runtime
a clear purpose, a call contract and an independent implementation.

## Stages

1. **AN-T-4108 · Refactoring 2 stage 1 - isolate runtimes.** Group
   the existing Programmatic Components under C15, declare their
   boundaries, and remove imports between Runtime implementations.
   Migrate the Model and Component Manifests, activate Rust Atom
   loading and Realization Graph analysis, and fix Runtime calls.

After Stage 1, port the DB Server to Rust behind its established call
contract. Profile the end-to-end path before selecting further ports.
