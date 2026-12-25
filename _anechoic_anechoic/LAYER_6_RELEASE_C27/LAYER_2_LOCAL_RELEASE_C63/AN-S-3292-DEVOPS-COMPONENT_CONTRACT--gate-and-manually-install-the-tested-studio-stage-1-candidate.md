---
atom_family: SPEC
atom_id: AN-S-3292
container:
  component: C63
tier: 0
context:
  template: component_contract
  viewpoint: DevOps
state:
  status: active
  version: 15
  updated_at: '2026-12-25T15:31:44Z'
relations:
  ANSWERS:
  - AN-S-3290
  IS_REPLACEMENT_FOR:
  - AN-S-3292@14
---

## Summary

Gate and manually install the tested Studio Stage 1 candidate

## Guarantee

Use Studio only. Freeze the source and verify the candidate under
`AN-S-4737@4`. Keep production running during the packaged smoke and live
canary. Do not install when a gate failed, evidence is incomplete, or
canary cleanup is unverified.

Install the verified candidate manually by its immutable image ID. A
separate Stage 1 cutover command is not required. Verify that the running
image is the tested image and that the selected Project is Ready on the
production port. Preserve existing Project artifacts and configuration.

## Claim

### Prose Claim

Bind the frozen revision and exact image ID to the passing Static, current
Active-Spec case provenance, host tool and effect, remaining local
functional, packaged smoke, and live canary receipts. Bind the same image ID to the manual installation and production
readiness evidence. A mutable tag or a healthy endpoint alone is insufficient.
Report the failed step and observed effects explicitly. Do not retry, roll
back, or launch the retired runtime as a fallback.
