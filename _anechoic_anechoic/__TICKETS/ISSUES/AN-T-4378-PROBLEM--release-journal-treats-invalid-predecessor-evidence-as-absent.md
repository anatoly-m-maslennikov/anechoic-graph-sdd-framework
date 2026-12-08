---
atom_family: TKT
atom_id: AN-T-4378
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:11:17.338276+00:00'
---

## Summary

Release journal treats invalid predecessor evidence as absent

## Claim

### Prose Claim

production_source_sha suppresses LocalReleaseError reading or validating prior journal and returns None (local_release_journal.py:170-188); runner passes that value as production_source_sha (local_release_runner_phases.py:138), indistinguishable from absent or unmatched proof.

Source `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state/local_release_journal.py:188`.

## Resolution criteria

Compare missing and invalid prior proof. Verify invalid data returns a diagnostic instead of a null source SHA without explanation.
