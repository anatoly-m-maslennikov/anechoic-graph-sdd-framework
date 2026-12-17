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

## Component Boundaries

```python
{}
```

## Formal Boundaries

```lean
import Manifest

open Anechoic.Programmatic

def componentBoundaries := (manifest .iweConsole).allow
```

## Component Contract

```lean
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def componentAPI := componentInventory .iweConsole
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .iweConsole).solution
```

### Startup

The user opens the Console through `open_console`. The browser binds the selected
Workspace and uses the API Backend for Console operations.

## Main library imports

The browser Solution uses Svelte, the CodeMirror SQL editor, and Tabulator
for result tables. The tests package uses Playwright for browser execution
and XState to generate model-based test paths.

```lean
import SolutionImports

open FormalSpec

namespace IweConsole

@[imports] def browser_imports : SolutionImports :=
  [.module "svelte", .module "@codemirror/lang-sql", .module "tabulator-tables"]

@[imports] def tests_imports : SolutionImports :=
  [.module "@playwright/test", .module "xstate"]

run_cmd check_imports_definition ``browser_imports
run_cmd check_imports_definition ``tests_imports

end IweConsole
```

## Exact Spec references

- [AN-S-5379@2-draft](../IWE_CONSOLE_C208/01_draft/AN-S-5379@2-draft-SPEC-ENTRY_MANIFEST--open-console.md) · open_console
- [AN-S-5380@2-draft](../IWE_CONSOLE_C208/01_draft/AN-S-5380@2-draft-SPEC-ENTRY_MANIFEST--select-workspace.md) · select_workspace
- [AN-S-5381@2-draft](../IWE_CONSOLE_C208/01_draft/AN-S-5381@2-draft-SPEC-ENTRY_MANIFEST--submit-workspace-action.md) · submit_workspace_action
