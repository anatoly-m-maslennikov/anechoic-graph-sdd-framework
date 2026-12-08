---
atom_family: TKT
atom_id: AN-T-4202
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T21:55:20.113736+00:00'
---
## Summary

dont reinvent the wheel, really

## Objective

Apply AN-S-1951 to Studio. Use the cases and review criteria in the Spec Draft AN-S-5255. Review each Component in scope for functionality that Studio can reuse from its own code, a maintained library, or a ready-to-run service. Identify the custom code each candidate could remove.

## Scope

Review the Database Server, API Backend, MCP gateway, Orchestrator, Atom loader, and Source Capture loader. Prefer changes that preserve the Component contract and reduce the amount of infrastructure Studio maintains.

## Done when

Each review records the candidate, the code or service it could replace, the Project responsibilities Studio must keep, the evidence for the decision, and the proposed change to the relevant Component Spec. Record the reason when the existing implementation is the better fit. Track adoption as separate work.