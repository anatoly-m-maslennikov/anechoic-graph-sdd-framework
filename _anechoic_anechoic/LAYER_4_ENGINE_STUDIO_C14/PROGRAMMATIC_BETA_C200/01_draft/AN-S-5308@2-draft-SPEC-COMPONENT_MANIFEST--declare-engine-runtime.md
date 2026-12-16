---
atom_family: SPEC
atom_id: AN-S-5308
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T15:40:53.031453+00:00'
---
## Summary

Declare Engine Runtime

## Purpose

Start and supervise enabled Projects and shared services. Own the work
queues and dispatch builder triggers.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C201',
    layer=1,
    name='Engine Runtime',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Boundaries

```lean
import Manifest
import RuntimeSupervision

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def supervised_services (service : Component) : Bool := runtimeServiceStartup.contains service
def component_boundaries := (manifest .engineRuntime).allow
def db_adapter_access : List Access := [.dbRead, .dbWrite, .dbProvision]
def file_adapter_access : List Access := [.fileRead, .fileFind]
```

## Component Contract

Start Engine Runtime with no Project or database arguments.

Start the shared services. Admit each enabled Project through its
Project Manifest. Open each admitted Project database, creating it
when needed, before publishing the bootstrap Model. API Backend reads Project readiness through
`project_readiness` after Atom and Relation Projection commits the
first queryable Atoms. Return one explicit error for a failed invocation.

Replace an owned DB Server, Backend, or MCP process after an unexpected
exit. Requests already dispatched retain their settled or unknown
outcome. A later request requires a separate invocation.

```lean
import ErrorPolicy
import EndpointAdmission
import RuntimeSupervision

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def component_api := admittedComponentInventory .engineRuntime

abbrev c201_start_input := Unit

inductive c201_database_outcome where
  | opened_existing | created_and_opened

inductive c201_startup_outcome where
  | shared_services_ready
  | project_ready (database : c201_database_outcome) (publication : ForegroundReceipt)
  | failed (project : Option String) (error : SharedFailure)

def service_restart := restartsRuntimeChild
```

## Solution

[AN-S-5417@1-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5417@1-draft-SPEC-DECISION--run-engine-runtime.md) · Run Engine Runtime

## Exact Spec references

- [AN-S-5329@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5329@2-draft-SPEC-ENTRY_MANIFEST--admit-project.md) · admit_project
- [AN-S-5330@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5330@2-draft-SPEC-ENTRY_MANIFEST--start-project.md) · start_project
- [AN-S-5331@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5331@2-draft-SPEC-ENTRY_MANIFEST--stop-project.md) · stop_project
- [AN-S-5332@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5332@2-draft-SPEC-ENTRY_MANIFEST--attach-shared-watcher.md) · attach_shared_watcher
- [AN-S-5333@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5333@2-draft-SPEC-ENTRY_MANIFEST--dispatch-processor.md) · dispatch_processor
- [AN-S-5334@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5334@2-draft-SPEC-ENTRY_MANIFEST--find-pending-formal-work.md) · find_pending_formal_work
- [AN-S-5335@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5335@2-draft-SPEC-ENTRY_MANIFEST--activate-formal-basis.md) · activate_formal_basis
- [AN-S-5336@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5336@2-draft-SPEC-ENTRY_MANIFEST--reload-project-manifest.md) · reload_project_manifest
- [AN-S-5337@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5337@2-draft-SPEC-ENTRY_MANIFEST--request-data-rebuild.md) · request_data_rebuild
- [AN-S-5338@2-draft](../ENGINE_RUNTIME_C201/01_draft/AN-S-5338@2-draft-SPEC-ENTRY_MANIFEST--project-readiness.md) · project_readiness
