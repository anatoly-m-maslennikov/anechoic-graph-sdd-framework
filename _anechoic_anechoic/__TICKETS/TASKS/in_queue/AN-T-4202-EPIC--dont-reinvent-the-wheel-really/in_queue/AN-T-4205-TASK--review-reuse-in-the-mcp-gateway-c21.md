---
atom_family: TKT
atom_id: AN-T-4205
container:
  atom: AN-T-4202
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T21:56:40.414079+00:00'
---
## Summary

Review reuse in the MCP gateway C21

## Work

Review C21's official Python MCP SDK integration. Identify hand-written stdio, Streamable HTTP, catalog adaptation, or result mapping that the SDK or existing shared code can replace. Consider the official Rust `rmcp` SDK if a Rust gateway is needed.

Check Tool listing and invocation for two Projects with different admitted Tools. Preserve Project selection, live Backend admission, and error behavior. Record the proposed C21 Spec change.

## Done when

AN-S-5255 records the decision, the code that reuse could remove, the evidence, and the proposed Component Spec change. Give a concrete reason if keeping the current implementation is the better fit.
