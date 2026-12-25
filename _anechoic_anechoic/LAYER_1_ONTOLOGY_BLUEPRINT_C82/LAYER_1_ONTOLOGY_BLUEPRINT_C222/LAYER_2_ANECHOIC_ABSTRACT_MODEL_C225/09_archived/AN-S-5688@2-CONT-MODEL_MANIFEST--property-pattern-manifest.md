---
Atom Family: SPEC
Atom ID: AN-S-5688
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5688@1
State:
  Status: archived
  Version: 2
---

## Summary

Property Pattern Manifest

## Meaning

A Property Pattern declares the names permitted for a Node's direct Properties, a Property's direct children, or global Properties. Its occurrence bounds count all matches. By default, it permits zero or more.

A Property Manifest specializes this rule to one permitted name. An explicit Pattern sets the allowed names for all direct Properties under its subject. Each named Property keeps its own occurrence bounds.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
instance : Coe PropertyRef PropertySubject where
  coe ref := .owned (.property ref)

def PropertySubject.path : PropertySubject → List String
  | .owned (.property ref) => ref.path
  | .owned (.node _) | .global => []

structure PropertyPattern where
  owner : PropertySubject
  names : List String
  cardinality : Cardinality := ⟨0, none⟩

def PropertyPattern.accepts (pattern : PropertyPattern) (property : PropertyManifest) : Bool :=
  decide (property.subject = pattern.owner) && pattern.names.contains property.property.name
```
