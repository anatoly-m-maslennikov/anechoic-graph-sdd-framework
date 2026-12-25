---
atom_family: SPEC
atom_id: AN-S-5379
container:
  component: C208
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

open_console

## Purpose

Open the selected Project Workspace in the browser. Use the Backend API,
Svelte for the Console, CodeMirror for SQL, and Tabulator for results.

## Formal Identity

```lean
import ServiceEntries
import ErrorPolicy

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def endpoint_identity : EndpointIdentity := ⟨.iweConsole, "open_console", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := open_console
```

## Formal Solution

```lean
namespace IweConsole.open_console

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "svelte", .module "@codemirror/lang-sql", .module "tabulator-tables"]

end IweConsole.open_console

def entrySolution : Option (List Step) :=
  (clientEntries.find? (fun candidate => candidate.identity == endpoint_identity.key)).map (·.solution)
```
