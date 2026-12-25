---
atom_family: SPEC
atom_id: AN-S-4737
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: draft
  version: 3
  updated_at: '2026-12-24T15:21:34Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4737@2
---

## Summary

Verify Local Release with a short smoke and live canary

## Claim

### Prose Claim

Run an executable release-Spec coverage check before implementation is
accepted for release. Compare each required workflow with the checked owner
Endpoint and the admitted public tool frontier. Report the workflow and
owner when its route is missing or excluded. A route match is necessary,
not sufficient: check the applicable operation contract and required owner
handoffs separately, and verify saved effects in the functional gate. Do not
weaken the Active frontier just to make a proposed release check pass.

Freeze the source and run the applicable static checks first. After they
pass, require the local functional query and lifecycle effect checks against
real production startup before building. Run the remaining registered local
functional checks and the image build in parallel; both must pass before
starting the candidate. Admit only Programmatic Beta for this cutover; never
build or launch Current as a fallback. Do not run individual-function or
method tests as a Studio gate.

Start the exact immutable candidate on non-production ports with isolated
state. Keep production running. Run short packaged end-to-end smoke checks
with two disposable Projects. Verify readiness, MCP, Project routing and
isolation. Execute inline read-only `query_run` and Atom create, status change, new
revision, and copy through the supported runtime boundary. Verify the query
rows and lifecycle effects. No SQL save, retained Result, paging, export or
Console gate belongs to this MVP. Readiness, ping, or tool discovery alone
does not pass this gate.
The old full packaged end-to-end suite is not required for Local Release.

After smoke passes, run a short canary of the live Project through the same
candidate on its non-production port. Scope writes to uniquely named temporary
Atoms under an already admitted fixture Component; no Component-management
tool is required. Verify the effects and cleanup, preserving other Project
artifacts. A live startup that cannot stage the admitted inventory blocks
cutover; do not omit inputs to make the canary pass. Missing or uncertain evidence, including cleanup, blocks
promotion; do not repeat an unsettled write.

Recheck the source, candidate identity, and passing gate evidence before
replacing production. Promote only that exact tested image and verify readiness
on the production port. A failed or incomplete gate does not authorize
stopping or replacing the production container.
