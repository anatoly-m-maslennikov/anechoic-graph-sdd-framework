---
atom_family: TKT
atom_id: AN-T-4186
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:12:28.667496+00:00'
---
## Summary

Separate Realization Graph building from Console and Code Analysis

## Work

After AN-T-4140, have the Orchestrator run C61 independently on staged Realization Graph facts and published Structure. Publish graph and Call Graph results through the DB Server. C73 computes code and test metrics and runs Lean trace checks using published inputs. C75 owns formal workflow Mermaid generation.

## Definition of Done

- Verify graph SQL parity and independent graph readiness when metrics run later. Verify Code Analysis reads the pinned workflow and that Console obtains graph data through the API Backend.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.
