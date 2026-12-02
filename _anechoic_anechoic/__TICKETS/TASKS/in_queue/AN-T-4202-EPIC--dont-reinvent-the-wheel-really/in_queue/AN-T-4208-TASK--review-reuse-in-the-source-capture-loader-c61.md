---
atom_family: TKT
atom_id: AN-T-4208
container:
  atom: AN-T-4202
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T21:58:11.132146+00:00'
---
## Summary

Review reuse in the Source Capture loader C61

## Work

Review the existing Tree-sitter grammars, file traversal, and staging code. Identify which helpers and watcher events can be shared with the Atom loader. Coordinate with AN-T-4200 on the shared watcher.

Compare full and incremental Source Capture on the same fixtures. Preserve Project scope, source locations, and graph inputs. Record the proposed change to the Spec that owns Source Capture.

## Done when

AN-S-5255 records the decision, the code that reuse could remove, the evidence, and the proposed Component Spec change. Give a concrete reason if keeping the current implementation is the better fit.
