---
atom_family: SPEC
atom_id: AN-S-4740
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4740@2
state:
  status: archived
  version: 3
  updated_at: '2026-12-01T05:28:30.711358+00:00'
---

## Summary

Check source ownership and boundaries

## Claim

### Prose Claim

Static checks Manifest import and export boundaries across Engine Studio.
Require Lean for state analysis. Fail when Lean is missing or execution
fails, and report unresolved state cases separately.

#### Runtime calls

Report resolved calls to named interfaces against the admitted Component
Manifests. Check Runtime hosts, call ranks, peer policy, and interface
declarations. Report unresolved call sites separately. Call boundaries
findings default to warnings.

#### Ownership and boundaries

Check source ownership and imports against the declared code boundaries.
Check declared state boundaries and Python child import boundaries. Check
Python launchers for bytecode containment and the independent launch roots
required by AN-S-3310. Apply AN-S-1342 to temporary and cache placement.

Check Test Package imports directly from source. A Test Package owns
its `__tests` subtree. Imports from outside that subtree require the
Test Suite to use the Package's registered `__shared.py` entry.

Put fixtures shared by several Test Packages in `test_support`
Packages. Only test code imports these Packages. Exclude them from
runtime images.
