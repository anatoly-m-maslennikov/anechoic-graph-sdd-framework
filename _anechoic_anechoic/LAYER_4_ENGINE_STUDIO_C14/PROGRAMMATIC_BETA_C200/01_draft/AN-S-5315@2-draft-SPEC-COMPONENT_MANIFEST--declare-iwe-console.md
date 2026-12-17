---
atom_family: SPEC
atom_id: AN-S-5315
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

Declare IWE Console

## Purpose

Provide the standalone browser Workspace.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C208',
    layer=2,
    name='IWE Console',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .iweConsole).allow

def componentAPI := componentInventory .iweConsole
```

## Solution

### Imports

The browser Solution uses Svelte, the CodeMirror SQL editor, and Tabulator
for result tables. The tests package uses Playwright for browser execution.

```lean
import SolutionImports

open FormalSpec

namespace IweConsole.Browser

@[imports] def imports : SolutionImports :=
  [.module "svelte", .module "@codemirror/lang-sql", .module "tabulator-tables"]

end IweConsole.Browser

namespace IweConsole.BrowserTests

@[imports] def imports : SolutionImports :=
  [.module "@playwright/test"]

end IweConsole.BrowserTests
```

### Declaration

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .iweConsole).solution
```

### Startup

The user opens the Console through `open_console`. The browser binds the selected
Workspace and uses the API Backend for Console operations.
