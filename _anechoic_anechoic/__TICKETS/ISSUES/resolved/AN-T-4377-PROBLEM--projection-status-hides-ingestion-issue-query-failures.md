---
atom_family: TKT
atom_id: AN-T-4377
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Projection status hides ingestion issue query failures

## Claim

### Prose Claim

_add_ingestion_issues suppresses HTTP and schema errors at projection.py:196-216; status awaits it and returns response(value) at 255-256, with no failure diagnostic or unavailable marker.

Observed in pilot commit a310911d4c at `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/OPERATIONS/projection.py:215`.

## Resolution criteria

Inject a failed ingestion issue query. Verify the status result includes an explicit unavailable reason or error.

## Resolution

The C91 status operation and its source file are absent on amm/dev, and C91 is absent from the compiled Project Structure. This records the retired handler under Studio C14.
