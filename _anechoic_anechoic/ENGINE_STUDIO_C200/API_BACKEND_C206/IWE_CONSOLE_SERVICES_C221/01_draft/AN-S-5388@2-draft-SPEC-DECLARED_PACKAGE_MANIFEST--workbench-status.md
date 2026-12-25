---
atom_family: SPEC
atom_id: AN-S-5388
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

workbench_status

## Purpose

Report Project data and ingestion status.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.workbench, "workbench_status", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := workbenchStatus "workbench_status" (some "status")
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleQueryEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
