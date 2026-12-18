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

Start enabled Projects and supervise the shared services. Own the work queues and dispatch builder triggers.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C201',
    parent='C200',
    order={"ordered": True, "number": 1},
    name='Engine Runtime',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import ErrorPolicy
import EndpointAdmission
import RuntimeSupervision

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def supervised_services (service : Component) : Bool := runtimeServiceStartup.contains service
def access := (manifest .engineRuntime).contract.access
def db_adapter_access : List Access := [.dbRead, .dbWrite, .dbProvision]
def file_adapter_access : List Access := [.fileRead, .fileFind]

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
