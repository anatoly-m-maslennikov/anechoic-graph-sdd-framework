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
  status: active
  version: 4
  updated_at: '2026-12-25T15:31:44Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4737@3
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

Freeze the source and run the applicable static checks first. Stage 1
builders default to the current Active Atom revisions as build authority.
Draft and archived revisions do not supply Model, Structure, Formal Spec,
schema, or release-case definitions on the default path. This does not
remove retained Project data or disable Draft lifecycle operations. After they
pass, require the local functional query and lifecycle effect checks against
real production startup before building. Run the remaining registered local
functional checks and the image build in parallel; both must pass before
starting the candidate. Admit only Studio (`ENGINE_STUDIO_C200`); never
build or launch the retired runtime as a fallback. Do not run individual-function or
method tests as a Studio gate.

Generate all non-Static release case definitions from the current Active
Spec: host effects, remaining native functional cases, packaged smoke, and
live canary. Before running any of them, require a Static check that verifies
the complete generated case inventory, the exact Active source identities,
revisions and content, and the same generated case artifacts used by the
runners. Reject handwritten, stale, non-Active, missing, duplicate, or extra
case definitions. Test setup, independent real-effect assertions, and
cleanup do not replace generated cases. Migration of Static test cases is
Stage 2 work. Measure the full required suite against a 15-minute target;
do not omit checks or introduce runtime deadlines to meet the target.

Start the exact immutable candidate on non-production ports with isolated
state. Keep production running. Run short packaged end-to-end smoke checks
with two disposable Projects. Verify readiness, MCP, Project routing and
data separation. Execute inline read-only `query_run` and Atom create, status
change, new revision, and copy through the supported runtime boundary. Verify
the query rows and lifecycle effects. Runtime permission and security probes
are not part of Stage 1; `query_run` may read external files. Keep Static
source import checks at error severity. No SQL save, retained Result, paging,
export, or Console gate belongs to this MVP. Readiness, ping, or tool discovery
alone does not pass this gate. The old full packaged end-to-end suite is not
required for Stage 1.

After smoke passes, run a short canary of the live Project through the same
candidate on its non-production port. Scope writes to uniquely named temporary
Atoms under an already admitted fixture Component; no Component-management
tool is required. Verify the effects and cleanup, preserving other Project
artifacts. A live startup that cannot stage the admitted inventory blocks
cutover; do not omit inputs to make the canary pass. Missing or uncertain
evidence, including cleanup, blocks installation. Report the failed step and
observed effects explicitly; do not retry or roll back.

Recheck the source, candidate identity, and passing gate evidence before
replacing production. Installation is manual and does not require a dedicated
cutover command. Install only the exact tested image by immutable ID and verify
Project Ready on the production port. A failed or incomplete gate does not
authorize stopping or replacing the production container.
