---
atom_family: SPEC
atom_id: AN-S-5870
container:
  component: C208
tier: 2
context:
  template: import_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
---

## Summary

Svelte Import Manifest

## Purpose

Mount IWE Console and support browser component lifecycle and state.

[Upstream API](https://svelte.dev/docs/svelte/svelte)

## Import declaration

```lean
import ImportManifest

open FormalSpec

namespace MainImports.svelte

def manifest : ImportManifest where
  registry := .npm
  package := "svelte"
  moduleName := "svelte"
  exports := ["mount", "onMount", "tick", "untrack"]

end MainImports.svelte
```
