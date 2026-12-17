---
atom_family: SPEC
atom_id: AN-S-5352
container:
  component: C211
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

load_anechoic

## Identity

```lean
import EndpointAdmission
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.anechoicLoader, "load_anechoic", .endpoint⟩
```

## Purpose

Parse the carrier format into `anechoic_loader.stg_atoms`. Record format
failures in `stg_ops_ingestion_issues_atoms` and started and terminal attempts
in `stg_ops_load_attempts`. Model validation belongs to the Atom Processor.

Use the [ingestion issue Table DDL](AN-S-5865@1-draft-SPEC-TABLE_DDL--define-anechoic-ingestion-issues.md)
for carrier format failures.

## Contract declaration

```lean
def entryContract : Contract := endpointContract load_anechoic
```

## Solution declaration

```lean
def entrySolution : Option (List Step) :=
  ((admittedComponentInventory .anechoicLoader).direct.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
