---
atom_family: SPEC
atom_id: AN-S-5904
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-18T15:49:12+00:00'
---

## Summary

Report skipped Manifests

## Claim

Skip each rejected Manifest and report its source and reason as a warning.
Continue with the admitted declarations. Report an operational build failure
as an error.

## Formal Claim

```lean
import FormalSpecBackend

namespace FormalSpec.Api

structure SkippedManifest where
  source : String
  diagnostic : String

def SkippedManifest.to_warning (skipped : SkippedManifest) : Warning :=
  ⟨skipped.diagnostic, some skipped.source⟩

theorem SkippedManifest.warning_keeps_evidence (skipped : SkippedManifest) :
    skipped.to_warning.source = some skipped.source ∧
      skipped.to_warning.diagnostic = skipped.diagnostic := ⟨rfl, rfl⟩

end FormalSpec.Api
```
