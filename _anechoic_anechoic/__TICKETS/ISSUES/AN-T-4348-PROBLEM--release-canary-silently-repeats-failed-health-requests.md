---
atom_family: TKT
atom_id: AN-T-4348
concern:
- subject: C19
  path: Project Structure.components
  relation: affects
container:
  component: C19
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Release canary silently repeats failed health requests

## Claim

### Prose Claim

_release_canary.py:226-247 catches health HTTP/read or JSON failures, discards them, then repeats the health request after sleep while container remains running; _await_canary is called at line 124. No diagnostic for the failed request.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/release_image/_release_canary.py:238`.

## Resolution criteria

Inject an HTTP or decoding failure into a canary health request. Verify one reported failure for that request and no automatic replay after it.
