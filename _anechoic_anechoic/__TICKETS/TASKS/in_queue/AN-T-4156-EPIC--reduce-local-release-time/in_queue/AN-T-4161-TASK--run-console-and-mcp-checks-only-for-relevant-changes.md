---
atom_family: TKT
atom_id: AN-T-4161
container:
  atom: AN-T-4156
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T13:30:57.272521+00:00"
---
## Summary

Run Console and MCP checks only for relevant changes

## Work

Always run the API checks. Run Console browser cases for changes to IWE Console or the API it uses. Run MCP behavior cases for changes to MCP Patchbay or the API it uses. Run only the API behavior checks when both surfaces and their API dependencies are unchanged.

Compare the accepted production source with the release candidate. Include relevant shared code, contracts, configuration, and test inputs. Record why each suite ran or was skipped. Run the suite when the release cannot establish that its inputs are unchanged.

## Acceptance

Verify API-only coverage for a candidate with unchanged Console, MCP, and API inputs. Verify selection for a Console change, an MCP change, and a shared API change. Keep production readiness and exact-image checks in the release flow.