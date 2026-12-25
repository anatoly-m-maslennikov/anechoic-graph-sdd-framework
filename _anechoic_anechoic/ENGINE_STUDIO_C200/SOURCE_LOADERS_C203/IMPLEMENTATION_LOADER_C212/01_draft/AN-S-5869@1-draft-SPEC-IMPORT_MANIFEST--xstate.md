---
atom_family: SPEC
atom_id: AN-S-5869
container:
  component: C212
tier: 2
context:
  template: import_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
---

## Summary

XState Import Manifest

## Purpose

Define and run the Implementation Loader's state machine and its asynchronous steps.

[Upstream API](https://stately.ai/docs/xstate/v5/invoke)

## Formal Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.xstate

def identity : ImportIdentity where
  registry := .npm
  package := "xstate"
  moduleName := "xstate"

end MainImports.xstate
```

## Formal Contract

```lean
namespace MainImports.xstate

def manifest : ImportManifest := ⟨identity, ["setup", "createActor", "fromPromise"]⟩

end MainImports.xstate
```

## Formal Solution

```lean
namespace MainImports.xstate

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.xstate
```
