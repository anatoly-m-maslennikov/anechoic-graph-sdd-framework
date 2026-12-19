---
atom_family: SPEC
atom_id: AN-S-5389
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

iwe_console_status

## Purpose

Report status to IWE Console.

## Formal Identity

```lean
import ConsoleEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "iwe_console_status", .endpoint⟩
```

## Formal Contract

```lean
def entryContract : Contract := workbenchStatus "iwe_console_status" none
```

## Formal Solution

```lean
def entrySolution : Option (List Step) :=
  (consoleQueryEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
