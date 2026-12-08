---
atom_family: SPEC
atom_id: AN-S-2248
container:
  component: C43
tier: 4
context:
  viewpoint: SWD
state:
  status: archived
  version: 5
  updated_at: 2026-11-09 07:45:15 +0400
---

## Summary

Expose every Workbench backend capability through MCP

## Claim scope

Workbench backend capabilities exposed through MCP.

## Claim

### Prose Claim

Implement each Workbench backend capability once in the shared backend. Expose it through web and MCP adapters with the same arguments, results, errors and saved URLs. Include `query_run(save=true)`, `query_page`, `query_check`, `query_schema`, `view_save`, `query_load` and `query_saved_list`. There is no separate `query_save` or `worksheet_save` capability. Browser-only preferences and local draft state are not backend capabilities and are not exposed through MCP.

Workspace and View coordination is a backend capability and is exposed through MCP with the same state as the embedded interface. Native Codex chat is outside Workbench; Workbench does not duplicate its conversation control.
