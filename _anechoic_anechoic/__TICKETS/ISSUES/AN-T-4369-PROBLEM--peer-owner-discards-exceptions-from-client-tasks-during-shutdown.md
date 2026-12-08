---
atom_family: TKT
atom_id: AN-T-4369
concern:
- subject: C68
  path: Project Structure.components
  relation: affects
container:
  component: C68
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Peer owner discards exceptions from client tasks during shutdown

## Claim

### Prose Claim

shared_peer_owner.py:241-266 sends errors for specified exception types but not unexpected exceptions; :272-277 discards completed tasks from clients, and :284-291 gathers remaining tasks with return_exceptions=True without inspecting results. An unexpected client task failure can therefore close the connection without its explicit diagnostic.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:291`.

## Resolution criteria

Inject an unexpected failure in a client task while shutdown drains it. Verify the error is observable at the caller or process diagnostic boundary.
