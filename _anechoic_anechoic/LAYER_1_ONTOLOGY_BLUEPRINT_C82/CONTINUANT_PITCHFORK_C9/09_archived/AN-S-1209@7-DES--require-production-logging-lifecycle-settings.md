---
atom_family: SPEC
atom_id: AN-S-1209
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 7
  updated_at: 2026-10-27 06:04:45 +0400
---
## Summary

Require production logging lifecycle settings

# Summary

Require production logging lifecycle settings

## Scope

production Logging Policies **and** their retention, access, sampling, rotation, maximum size, back-pressure, unavailable-sink, **and** disk-pressure conditions.

## Claim

a production Logging Policy **must** define retention, access, sampling, rotation, maximum size, back-pressure, unavailable-sink behavior, **and** disk-pressure behavior.

## Details

these settings define the policy’s retention **and** delivery controls.
