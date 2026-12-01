---
atom_family: TKT
atom_id: AN-T-4187
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:17:18.455202+00:00'
---
## Summary

Unify Studio API routing and retire API Mixer Beta

## Work

Expose one API Backend to MCP and IWE Console. Route Workbench operations to C45, source rebuilds to the Orchestrator, and lifecycle commands directly to AN-T-4173 Tools. Move useful C91 routes and tests and its build-time OpenAPI generator to the API Backend. Retire C91 launch paths and Component declarations after the move.

## Definition of Done

- Exercise both frontends, saved Workbench queries and Views, direct Atom Tools, and the packaged OpenAPI contract. Verify the Runtime Call Graph has no frontend-to-frontend calls and that MCP and IWE Console each call only the API Backend.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
