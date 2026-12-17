---
atom_family: SPEC
atom_id: AN-S-5379
container:
  component: C208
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

open_console

## Purpose

Open the browser Console for the selected Project.

## Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.iweConsole, "open_console", .endpoint⟩
```

## Contract

```lean
def entryContract : Contract := open_console
```

## Solution

```lean
/-
The browser Solution uses Svelte, the CodeMirror SQL editor, and Tabulator
for result tables.

Startup

The user opens the Console through `open_console`. The browser binds the selected
Workspace and uses the API Backend for Console operations.
-/

namespace IweConsole.open_console

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "svelte", .module "@codemirror/lang-sql", .module "tabulator-tables"]

end IweConsole.open_console

def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == entryIdentity)).map (·.solution)
```
