---
atom_family: SPEC
atom_id: AN-S-5353
container:
  component: C212
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

load_implementation

## Identity

```lean
import EndpointAdmission
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.implementationLoader, "load_implementation", .endpoint⟩
```

## Purpose

Capture code, imports, and calls into `implementation_loader.stg_realization`.
Record format failures in `stg_ops_ingestion_issues_realization`.

## Contract declaration

```lean
def entryContract : Contract := endpointContract load_implementation
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .implementationLoader).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```

## Main library imports

Use CodeGraph's programmatic package to extract direct implementation facts
from admitted source. The Implementation Loader stages those facts for
Implementation Analysis.

```lean
import SolutionImports

open FormalSpec

namespace ImplementationLoader

@[imports] def load_implementation_imports : SolutionImports :=
  [.module "@colbymchenry/codegraph"]

run_cmd check_imports_definition ``load_implementation_imports

end ImplementationLoader
```
