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
  status: "archived"
  version: 2
  updated_at: "2026-11-29T09:57:22.316429+00:00"
---
## Summary

Centralize Local Release test gates

## Objective

Select the active release checks in one `test_gates.toml` file owned by
Local Release (C63). Studio owns the Test Suite, test registration,
and QA Policy.

## Acceptance

- Give every Studio test suite an explicit on/off switch in the file.
  Preserve the default release sequence. Keep Host Functional off by
  default and retain the Full and Fast options.
- Add a Static check that reports tests outside every registered suite
  and suites without a matching switch. Check membership even for suites
  that are off.
- Validate the configuration before release effects. Pin the effective
  plan for Continue and record it in the release evidence.
- Update the Spec and operator guide. Verify selection, invalid
  configurations, suite coverage, and Continue with focused tests.
