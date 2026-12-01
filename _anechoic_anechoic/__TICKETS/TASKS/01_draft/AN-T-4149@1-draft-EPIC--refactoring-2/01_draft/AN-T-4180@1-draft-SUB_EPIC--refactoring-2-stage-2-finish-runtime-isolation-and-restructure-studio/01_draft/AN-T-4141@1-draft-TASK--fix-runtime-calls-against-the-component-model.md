---
atom_family: TKT
atom_id: AN-T-4141
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:57:52.567652+00:00'
---

## Summary

Fix Runtime calls against the admitted Component Model

## Work

Compare realized calls with admitted Runtime hosts, ranks, peer
policies and named contracts. Correct invalid calls through the
appropriate interface or move responsibility to the declared owner.

## Definition of Done

- All resolved inter-Runtime calls follow the admitted direction,
  peer policy and named contracts. Record unresolved calls with
  their source evidence and validate the known Runtime entry points
  with cross-process tests.
- Cold startup, watcher refresh, lifecycle writes, and queries from
  IWE Web and MCP pass. Record foreground Ready and Archive completion.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
