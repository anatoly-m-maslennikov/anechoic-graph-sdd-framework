---
Atom Family: SPEC
Atom ID: AN-S-5822
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
State:
  Status: archived
  Version: 1
---

## Summary

Node Declarations

## Meaning

Describe a Node declaration and its placement under Graph.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
abbrev NodeRef := Anechoic.AbstractModel.Node

def NodeRef.name (ref : NodeRef) : String := Anechoic.AbstractModel.Node.name ref

structure Node where
  ref : NodeRef
  properties : List String
  authority : String

def node_parent : ModelRelationFact :=
  ⟨"Graph/Node", is_contained_by, graph.name⟩
```
