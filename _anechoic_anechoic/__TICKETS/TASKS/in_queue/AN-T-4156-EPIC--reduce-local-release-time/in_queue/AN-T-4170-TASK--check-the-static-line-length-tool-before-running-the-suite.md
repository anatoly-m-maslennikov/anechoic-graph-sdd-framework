---
atom_family: TKT
atom_id: AN-T-4170
container:
  atom: AN-T-4156
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T13:44:38.063602+00:00"
---
## Summary

Check the Static line-length tool before running the suite

## Evidence

The broader Static run reached all 69 tests and failed the line-length check because EditorConfig Checker (ec) was missing from PATH. The tool is already pinned in the engine Dev dependency group.

## Work

Run the enabled line-length check with the tool from the locked engine environment. Check that the Static command can resolve it before running the suite. Give an actionable diagnostic if the tool is unavailable. Keep the current default for enabling the check.

## Acceptance

From a clean release checkout without a global ec, verify that the normal command can use the locked tool when the line-length check is enabled. With the tool missing, verify that the prerequisite check stops before the 69-test run. With the line-length check disabled, verify that it requires no ec.