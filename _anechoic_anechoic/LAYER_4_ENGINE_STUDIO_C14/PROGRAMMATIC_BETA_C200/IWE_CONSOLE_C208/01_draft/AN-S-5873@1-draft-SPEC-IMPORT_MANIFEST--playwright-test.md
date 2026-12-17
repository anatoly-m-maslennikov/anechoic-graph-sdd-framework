---
atom_family: SPEC
atom_id: AN-S-5873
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

Playwright Test Import Manifest

## Purpose

Run IWE Console browser tests and check their observable results. This is a test package dependency.

[Upstream API](https://playwright.dev/docs/api/class-test)

## Import declaration

```lean
import ImportManifest

open FormalSpec

namespace MainImports.playwright_test

def manifest : ImportManifest where
  registry := .npm
  package := "@playwright/test"
  moduleName := "@playwright/test"
  exports := ["test", "expect", "defineConfig"]

end MainImports.playwright_test
```
