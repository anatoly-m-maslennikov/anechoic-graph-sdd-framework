---
atom_family: SPEC
atom_id: AN-S-4740
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: archived
  version: 2
  updated_at: '2026-11-29T09:23:25.908805+00:00'
---

## Summary

Check source ownership and boundaries

## Claim

### Prose Claim

Static checks Manifest import and export boundaries across Engine Studio.
Require Lean for state analysis. Fail when Lean is missing or execution
fails, and report unresolved state cases separately.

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
