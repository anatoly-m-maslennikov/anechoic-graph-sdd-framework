---
atom_family: SPEC
atom_id: AN-S-4735
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: active
  version: 1
  updated_at: '2026-11-26T16:36:43.714994+00:00'

---

## Summary

Analyze the full checkout before release

## Claim

### Prose Claim

#### Full-checkout scope

The Static phase covers the full Engine checkout from the locked Engine
development environment with its declared tooling available. Its selection
is checkout-wide, not changed-Package selection.

#### Static work and evidence

Run each source analyzer once and run the Static analyzer tests. Include the
declared source-quality, ownership, and boundary checks. Record analyzer
diagnostics and test results without mutating source.

Check Test Suite membership across the checkout. Each Test Package
`__shared.py` entry must have one owning suite. Every runnable test
must belong to a suite. Every suite must have one switch in Release's
`test_gates.toml`, including suites switched off.
