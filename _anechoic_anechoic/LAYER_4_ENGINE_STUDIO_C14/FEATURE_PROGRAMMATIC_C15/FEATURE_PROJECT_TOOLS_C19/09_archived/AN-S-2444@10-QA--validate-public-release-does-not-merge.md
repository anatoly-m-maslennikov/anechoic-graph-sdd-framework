---
atom_family: SPEC
atom_id: AN-S-2444
container:
  component: C19
tier: 5
context:
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: 2026-10-27 06:04:45 +0400
---
## Summary

Validate public release does not merge

# Summary

Validate public release does not merge

## Scope

one public-release effect declaration.

## Claim

**the Operator** **must** verify that the native public-release binding exposes no merge, approval, target-retargeting, protected-branch update, tag, or deployment effect and ends with an open PR result only.

## Details

The absence of merge is verified from the declared binding and mocked effect trace, not inferred from intent.
