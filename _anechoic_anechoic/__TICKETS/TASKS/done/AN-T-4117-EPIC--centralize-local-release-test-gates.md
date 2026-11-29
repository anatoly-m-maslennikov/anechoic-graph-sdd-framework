---
atom_family: TKT
atom_id: AN-T-4117
container:
  component: C63
priority: 2
context:
  template: task
  label: Epic
state:
  status: "done"
  version: 3
  updated_at: "2026-11-29T10:22:30.749199+00:00"
---
## Summary

Centralize Local Release test gates

## Objective

Select the active release checks in one `test_gates.toml` file owned by
Release. Studio owns the Test Suite, test registration, and QA Policy.

## Release layers

1. Test Gates owns `test_gates.toml` and the suite entry points.
2. Runtime Images builds the candidate image.
3. Local Release runs the enabled gates and installs the candidate.
4. Public Release prepares the public release.

## Acceptance

- Give every Studio test suite an explicit on/off switch in the file.
  Preserve the default release sequence. Keep Host Functional off by
  default and retain the Full and Fast options.
- Add a Static check that reports tests outside every registered suite
  and suites without a matching switch. Check membership even for suites
  that are off. Require exactly one suite entry to register each
  Test Package's `__shared.py` entry.
- Validate the configuration before release effects. Pin the effective
  plan for Continue and record it in the release evidence.
- Update the Spec and operator guide. Verify selection, invalid
  configurations, suite coverage, and Continue with focused tests.
