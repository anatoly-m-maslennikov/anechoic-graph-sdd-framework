---
atom_family: SPEC
atom_id: AN-S-5353
container:
  component: C212
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

load_implementation

## Purpose

Capture code, imports, and calls into `implementation_loader.stg_realization`.
Record format failures in `stg_ops_ingestion_issues_realization`.

## Identity

```lean
import EndpointAdmission
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.implementationLoader, "load_implementation", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := endpointContract load_implementation
```

## Solution

```lean
/-
Startup

Engine Runtime enables the subscription on the same watcher after compatible Model,
Structure, and Architecture publications. `load_implementation` stages one batch.

Use CodeGraph to extract direct implementation facts from admitted source
and XState to model the Implementation Loader's runtime transitions. Stage
the facts in the selected Project for Implementation Analysis to publish
in its Realization Graph.



Supporting Endpoints

Model the CodeGraph indexing call and the XState actor operations used
by the loader as supporting Endpoints. Use import Contracts tied to the
declared modules. The public Component Endpoint is `load_implementation`.
-/

namespace ImplementationLoader.load_implementation

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "@colbymchenry/codegraph", .module "xstate"]

end ImplementationLoader.load_implementation

def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .implementationLoader).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
