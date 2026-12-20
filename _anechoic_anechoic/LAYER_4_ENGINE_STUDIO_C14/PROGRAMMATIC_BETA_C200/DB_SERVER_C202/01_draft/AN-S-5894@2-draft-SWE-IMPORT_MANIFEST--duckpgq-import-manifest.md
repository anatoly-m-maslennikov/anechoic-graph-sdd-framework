---
atom_family: SPEC
atom_id: AN-S-5894
container:
  component: C202
tier: 2
context:
  template: import_manifest
  viewpoint: SWE
state:
  status: draft
  version: 2
---

## Summary

DuckPGQ Import Manifest

## Purpose

Provide CREATE PROPERTY GRAPH and GRAPH_TABLE for the Stage 2 Realization Graph.
Use DuckPGQ built for the exact DuckDB version and target platform.

## Formal Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.duckpgq

def identity : ImportIdentity where
  registry := .duckdbCommunity
  package := "duckpgq"
  moduleName := "duckpgq"

end MainImports.duckpgq
```

## Formal Contract

```lean
namespace MainImports.duckpgq

def manifest : ImportManifest := ⟨identity, ["CREATE PROPERTY GRAPH", "GRAPH_TABLE"]⟩

end MainImports.duckpgq
```

## Formal Solution

```lean
namespace MainImports.duckpgq

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.duckpgq
```
