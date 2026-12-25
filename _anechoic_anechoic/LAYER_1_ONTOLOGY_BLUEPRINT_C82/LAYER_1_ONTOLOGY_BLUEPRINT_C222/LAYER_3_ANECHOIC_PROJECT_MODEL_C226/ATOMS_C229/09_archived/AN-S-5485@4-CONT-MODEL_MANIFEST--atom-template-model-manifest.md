---
Atom Family: SPEC
Atom ID: AN-S-5485
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5485@1
  - AN-S-5485@2
  - AN-S-5485@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom Template Model Manifest

## Meaning

An Atom Template names a concrete choice within an Atom family.
The family sets which Templates it accepts and whether it has a default.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5724
import Anechoic.Atoms.AN_S_5822
structure AtomTemplate where
  name : String
  scope : TemplateScope
  parent : NodeRef
  token : String
  aliases : List String := []
  default : Bool := false
  allows_omission : Bool := false

def AtomTemplate.ref (template : AtomTemplate) : NodeRef :=
  ⟨template.parent.name ++ "//" ++ template.name⟩

def AtomTemplate.accepts (template : AtomTemplate) (token : String) : Bool :=
  token == template.token || template.aliases.contains token

def template_in_branch (template : Option NodeRef) (ancestor : NodeRef) : Bool :=
  template.any fun ref => ref == ancestor || ref.name.startsWith (ancestor.name ++ "//")
```
