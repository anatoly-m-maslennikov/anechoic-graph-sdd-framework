---
atom_family: TKT
atom_id: AN-T-4187
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:17:18.455202+00:00'
---
## Summary

Unify Studio API routing and retire API Mixer Beta

## Work

Expose one API Backend to MCP and IWE Console. Route Workbench operations to C45, source rebuilds to the Orchestrator, and lifecycle commands directly to AN-T-4173 Tools. Move useful C91 routes and tests and its build-time OpenAPI generator to the API Backend. Retire C91 launch paths and Component declarations after the move.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace MCP and IWE Console to the API Backend in the Runtime Call Graph.
Use both frontend routes to check saved queries, Views and direct Atom
Tools. Check the packaged OpenAPI contract on the candidate.

## Definition of Done

- Exercise both frontends, saved Workbench queries and Views, direct Atom Tools, and the packaged OpenAPI contract. Verify the Runtime Call Graph has no frontend-to-frontend calls and that MCP and IWE Console each call only the API Backend.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Execution receipt

AN2 completed C63 Local Release `an-t-4187-openapi-full` on source
`39e6a4867c4962aa8ee0fa94fb48ea1a2dbd1c11`, tree
`c30b0b8c2439caeab711051bb5e1cece0352e31f`. The release receipt is
`.anechoic_runtime/simple_local_release/reports/an-t-4187-openapi-full.md`,
with SHA-256
`fd07c1032c8eb3f70d24f165d3f1abc7e9ce13d2274b9fd903880e0f72225896`.

Preflight, Static, Dev E2E Canary, and Verify Candidate Canary recorded the
same source SHA. Dev E2E passed 87 Workspace and 36 Project browser cases.
Packaged smoke verified the Rust poll watcher and reused the Dev E2E database.

Before installation, the canary compared the packaged Backend OpenAPI 3.1.0
document byte-for-byte with the staged source export. It recorded:

```text
ANECHOIC_CANARY_OPENAPI sha256:1a1d68dcf724ab426028a637cf36eac19ac309dabe4076e349a9e700d1eea83d 1317a9a19df3bcd2efb6934e4846f1db3b9544c5722d0aa17b7349629fdd5814
```

The isolated checks exercised MCP and IWE Console, saved queries and Views,
direct Atom Tools, and source rebuilds. The Runtime Call Graph reported zero
denied calls. The live route checks traced both frontends to C116.

The receipt records the verified image on port 7777 in container
`9596f6f639f36e56f9e48e66fe295447a46c65c50f05af5a3389bbcdc5274d5d`.
AN2 observed MCP Ready, Archive complete, zero ingestion issues, and
56,335 Atoms, including 50,534 Archived.

On the installed runtime, `GET /` returned HTTP 200 for the Tool catalog.
`POST /anechoic/Anechoic/api/run` returned HTTP 200 and `[[42]]`.
The browser cases exercised the Project-qualified Workbench URL. Both the
exact base and C116 register `/anechoic/iwe-console/{project_name}`.
The bare path returned HTTP 404 in the installed probe and both route checks.

C63 final cleanup removed prior container
`91f1406614f2bd26c5de06a4e54affe1decca0b95a63cfe72261993fddde88ef`
and purged images
`sha256:62311aa1b3c628463a4ba4d587f88df493b22a4a3e61b7b363348f6fc23b17a5`
and `sha256:f365bbe88f5fee431827fcf69486eceb734697431272eddb7f16b2f5d1a61191`.
It also removed 14,136 temporary paths older than 48 hours.

AN2 retained the initial failure receipt and log and the aborted Continue
receipt and log in thread `thr_5je2jn33zw` under `an-t-4187-retry-evidence/`.
Container observations remain under `an-t-4187-evidence/`.
