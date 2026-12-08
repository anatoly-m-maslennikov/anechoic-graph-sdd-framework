---
atom_family: TKT
atom_id: AN-T-4383
concern:
- subject: C35
  path: Project Structure.components
  relation: affects
container:
  component: C35
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Draft promotion removes an archive after source recheck fails

## Claim

### Prose Claim

A source recheck fault injection called the custom rollback, removed the new archive, and returned source_changed. Native DuckDB transaction abort has a separate policy.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/drafts/revision/_revision_commit.py:128`.

## Resolution criteria

Inject a read error after the previous revision has been archived. Verify one explicit failure and a report of the known archive effect without an application-level compensating delete.
