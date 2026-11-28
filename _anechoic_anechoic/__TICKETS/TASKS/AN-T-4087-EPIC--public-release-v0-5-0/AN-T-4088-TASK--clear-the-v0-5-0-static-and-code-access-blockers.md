---
atom_family: TKT
atom_id: AN-T-4088
container:
  atom: AN-T-4087
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-11-28T08:08:02+00:00'
---
## Summary

Clear the v0.5.0 Static and Code Access blockers

## Work

Close the release-blocking findings in AN-T-4065 and AN-T-4067.
Resolve the denied imports in AN-T-3978 at their owning Package
entries and Active Manifests. Keep test access grants local to tests.

The Operator deferred 79-character source width. Keep the findings in
AN-T-4065. Run the other Static checks, including 45/300.

## Acceptance

AN-T-4068 has a passing full-checkout Static and Realization Graph
receipt in the locked environment. It records the Git revision and
exact Model and Manifest pins. All required Static checks pass.

Require zero denials, undeclared bypasses, and production imports from
Test Packages. Record the disposition of uncertain imports. Reuse
the exact receipt in the candidate gate when its inputs match.

## Progress

Working-checkout Static passes the bytecode check. Source width is
disabled in the Engine suite config. The latest Model and Manifest
scan cleared the original 31 Code Access denials.

The AN-T-4095 owner moved its temporary test outside the checkout
and passed the scoped C53 Code Access check. Release and host test
launches use the existing Project bytecode cache boundary. The
sealed-candidate Static and Realization Graph receipts remain open.

Trial source `56ea40c6213a` passed 53 Static tests. Its full graph
found six extra denied imports in Release tests. The tests now use
the owning Package entries, and the scoped DevOps check passes.
Repeat both gates on the corrected candidate.
