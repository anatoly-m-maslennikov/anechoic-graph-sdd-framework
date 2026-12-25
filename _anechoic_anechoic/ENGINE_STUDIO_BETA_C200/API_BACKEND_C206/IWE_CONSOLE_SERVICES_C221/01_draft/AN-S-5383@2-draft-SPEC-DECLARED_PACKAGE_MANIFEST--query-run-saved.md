---
atom_family: SPEC
atom_id: AN-S-5383
container:
  component: C221
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

query_run_saved

## Purpose

Run read-only SQL and save its SQL definition.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.workbench, "query_run_saved", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := queryRunSaved
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleQueryEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
