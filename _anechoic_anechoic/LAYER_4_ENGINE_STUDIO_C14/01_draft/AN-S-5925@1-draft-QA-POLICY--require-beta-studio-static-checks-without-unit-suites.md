---
atom_family: SPEC
atom_id: AN-S-5925
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T14:11:56Z'
---

## Summary

Require Beta Studio static checks without unit suites

## Claim

### Prose Claim

Run the applicable static checks for Programmatic Beta and the shared source
it uses. Preserve their configured findings and severities. Static analysis
may inspect individual functions and methods; it does not execute them as
unit tests.

Do not register, execute, or count individual-function or individual-method
unit tests in Studio QA. Testing a supported functional boundary is not a unit
test merely because its harness uses a unit-test runner. Replace relevant
coverage with a functional, end-to-end or canary check at a supported Beta
boundary, or record the uncovered requirement explicitly.
