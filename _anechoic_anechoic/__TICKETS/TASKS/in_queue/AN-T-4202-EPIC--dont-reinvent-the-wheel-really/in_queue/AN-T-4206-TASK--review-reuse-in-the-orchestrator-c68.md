---
atom_family: TKT
atom_id: AN-T-4206
container:
  atom: AN-T-4202
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T21:57:07.426856+00:00'
---
## Summary

Review reuse in the Orchestrator C68

## Work

Compare C68's hand-written HTTP handler with C91's Starlette and Uvicorn serving pattern. Identify the transport code that can be removed. Consider a durable workflow service only when a demonstrated job recovery requirement justifies it.

Check the existing Unix-socket callers, permissions, request limits, shutdown, and worker start and recovery. Preserve generation admission. Record the proposed C68 Spec change.

## Done when

AN-S-5255 records the decision, the code that reuse could remove, the evidence, and the proposed Component Spec change. Give a concrete reason if keeping the current implementation is the better fit.
