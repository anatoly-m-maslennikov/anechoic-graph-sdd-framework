---
atom_family: TKT
atom_id: AN-T-4120
container:
  atom: AN-T-4119
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-29T14:41:50.158006+00:00"
---

## Summary

Run Console browser checks in Dev E2E Canary

## Work

Build the Console on the host and run the existing Playwright scenarios against the disposable Project. Collect MCP and browser failures in one report. A failed independent scenario must leave the remaining scenarios runnable. Retain browser traces.
