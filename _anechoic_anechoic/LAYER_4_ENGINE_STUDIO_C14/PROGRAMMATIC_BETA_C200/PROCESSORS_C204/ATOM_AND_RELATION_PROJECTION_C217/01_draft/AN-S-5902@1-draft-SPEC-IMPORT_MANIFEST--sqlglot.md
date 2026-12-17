---
atom_family: SPEC
atom_id: AN-S-5902
container:
  component: C217
tier: 2
context:
  template: import_manifest
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-17T20:23:41Z'
---

## Summary

SQLGlot Import Manifest

## Purpose

C217 imports `sqlglot.exp` to render DuckDB SQL from the compiled Model
and resolved Templates. It renders the projected table definition and
parameterized row projection. The DB Adapter owns database execution
and transaction settlement.

[SQLGlot API](https://sqlglot.com/sqlglot.html)

## Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.sqlglot

def identity : ImportIdentity where
  registry := .pypi
  package := "sqlglot"
  moduleName := "sqlglot"

end MainImports.sqlglot
```

## Contract

```lean
namespace MainImports.sqlglot

def manifest : ImportManifest := ⟨identity, ["exp"]⟩

end MainImports.sqlglot
```

## Solution

```lean
namespace MainImports.sqlglot

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.sqlglot
```
