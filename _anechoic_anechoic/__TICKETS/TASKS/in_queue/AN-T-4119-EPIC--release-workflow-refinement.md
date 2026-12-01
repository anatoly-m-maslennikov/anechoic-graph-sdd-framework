---
atom_family: TKT
atom_id: AN-T-4119
container:
  component: C27
priority: 2
context:
  template: task
  label: Epic
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-29T14:36:26.377701+00:00"
---

## Summary

Release workflow refinement

## Objective

Run complete MCP and browser behavior checks on the host, then check the production image on a temporary port before promotion.

## Work

1. Make the default release sequence Preflight, Static, full Dev E2E Canary, production image build, packaged smoke, and production promotion.
2. Run browser scenarios in the Dev E2E Canary. Finish independent cases when one fails and continue the same run by replaying unresolved cases with their prerequisites.
3. Build the production image without test tools or profilers. Verify Docker health, MCP, database initialization, and expected Current, Draft, and Archived Atom revisions on a disposable Project. Promote that exact image after the checks pass.

## Acceptance

Keep the current production container through candidate verification. Record source, case results, exact image, and readiness. Keep start, continue, and abort as maintained Release commands.
