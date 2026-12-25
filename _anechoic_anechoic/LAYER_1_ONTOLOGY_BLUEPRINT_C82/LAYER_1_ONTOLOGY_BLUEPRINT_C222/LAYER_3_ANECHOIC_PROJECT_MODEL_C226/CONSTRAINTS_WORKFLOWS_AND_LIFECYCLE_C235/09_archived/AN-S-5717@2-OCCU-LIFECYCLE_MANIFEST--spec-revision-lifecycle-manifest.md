---
Atom Family: SPEC
Atom ID: AN-S-5717
Context:
  Template: lifecycle_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/OCCU
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5717@1
State:
  Status: archived
  Version: 2
---

## Summary

Spec Revision Lifecycle Manifest

## Meaning

Spec revisions start in Draft and move forward.
Ready is Future and Active is Current.

## Formal Manifest

```lean
def spec_revision_lifecycle : LifecycleManifest where
  subject := spec_atom_family.1.name
  statuses := allowed_atom_statuses .spec
  initial_status := "draft"
  transitions := [
    ⟨"draft", "ready", .promote, true⟩,
    ⟨"ready", "active", .promote, false⟩,
    ⟨"draft", "active", .promote, true⟩,
    ⟨"active", "archived", .change_status, false⟩,
    ⟨"draft", "archived", .change_status, true⟩
  ]
```
