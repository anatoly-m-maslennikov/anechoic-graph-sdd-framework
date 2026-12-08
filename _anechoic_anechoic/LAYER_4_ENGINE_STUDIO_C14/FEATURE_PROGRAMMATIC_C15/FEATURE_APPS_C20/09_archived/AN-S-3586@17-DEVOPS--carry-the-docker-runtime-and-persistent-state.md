---
atom_family: SPEC
atom_id: AN-S-3586
container:
  component: C20
tier: 5
context:
  viewpoint: DevOps
state:
  status: archived
  version: 17
  updated_at: 2026-11-09 07:45:14 +0400
---

## Summary

carry the Docker runtime **and** persistent state

## Claim

### Prose Claim

the Docker runtime **must** be carried by Dockerfile, a restrictive build-context ignore file, Compose configuration **and** explicit runtime adapters.

## Details

### Scope

WORKFLOW_ORCHESTRATOR's Docker image, configuration **and** persistent Carriers.

- Dockerfile, build-context ignore file, Compose configurations, lifecycle controller **and** service entrypoints: `LAYER_2_FRAMEWORK_ENGINE/FEATURE_PROGRAMMATIC/FEATURE_APPS/APP_WORKFLOW_ORCHESTRATOR/docker/`.
- shared proposal, namespace **and** host bridge adapters: `remote_agent.py`, `runtime_config.py` **and** `docker_bridge.py` beside the existing orchestrator executor.
- image: supported Python 3.14, pinned uv **and** Codex CLI, Engine source **and** locked dependency groups; no Project source Atoms, credentials **or** generated state.
- services: `worker`, `agent` **and** optional stdio `mcp`; one Project-scoped Compose name, no host ports **or** Docker socket mounts.
- worker/MCP: one Project filesystem mounted at `/project`; authority, installed execution state, Temporary State, runtime state **and** reports retain their existing relative paths. this preserves atomic publication from `.anechoic_tmp/` to admitted destinations.
- Git metadata **and** the Project's Engine mirror are read-only. executable code **and** locked dependencies remain in the immutable image at `/workspace`; the Agent receives no Project mount.
- Docker scheduler, worker control **and** frozen requests: `.anechoic_install/workflow_orchestrator/docker/`. native scheduler files remain separate.
- Action request: `context`, `phase`, `timeout`; response: `report_json`, `candidate_content`, `confidence`. HTTP endpoints are `/health` **and** `/execute` **only** on the private container network.
- Agent authentication: explicit read-only credential seed **and** private persistent authentication volume, excluded from the image; mock configuration uses no credentials.
- complete Workflow reports remain `tmp/RMED Atoms Base Revise/<run_id>.md`; confirmed events use the existing shared Journal.

## Semantics

The retained AI-Agent service and its credentials are conditional on separately admitted AI-Agent execution. They do not require the current deterministic runtime to start or restore that service. The MCP and worker boundaries remain applicable to retained deterministic execution.
