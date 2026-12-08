---
atom_family: TKT
atom_id: AN-T-4349
concern:
- subject: C16
  path: Project Structure.components
  relation: affects
container:
  component: C16
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Retired methodology compiler silently ranks invalid priorities

## Claim

### Prose Claim

The retired Applicable Methodology compiler still maps an unrecognized priority to zero. The source reader passes the raw scalar to the ranker. A focused probe confirmed that bogus and 0 rank identically. An active runtime caller was not established.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/COMPILE_APPLICABLE_METHODOLOGY/METHODOLOGY_READING/methodology_conflicts.py:54`.

## Resolution criteria

Verify the retired compiler is absent from shipped and callable code. If a consumer remains, report the invalid priority explicitly without converting it to rank zero.
