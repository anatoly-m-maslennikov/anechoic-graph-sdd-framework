---
Atom Family: SPEC
Atom ID: AN-S-5664
Concern:
  Subject: Node
  Path: Graph
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5664@1
State:
  Status: archived
  Version: 2
---

## Summary

Node Manifest

## Meaning

Graph contains Node. A Node lists its direct Properties.
A Node Manifest imports the eDSL, its direct parent, and the Relation that links them.
The canonical root imports only the eDSL. Each additional import must supply a used declaration.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5647
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5789
structure NodeRef where
  name : String
  deriving DecidableEq

structure Node where
  ref : NodeRef
  properties : List String
  authority : String

def node_parent : ModelRelationFact :=
  ⟨"Graph/Node", is_contained_by, graph.name⟩

def node_manifest_import_issue (base : String) (placement : Option (String × String))
    (actual extra_imports : List String) : Option String := do
  let required := base :: (placement.toList.flatMap fun (parent, relation) => [parent, relation])
  if placement.isNone && !extra_imports.isEmpty then
    return "the canonical root imports only the eDSL"
  if !(decide extra_imports.Nodup) then
    return "duplicate additional import"
  if let some dependency := extra_imports.find? required.contains then
    return s!"additional import repeats required dependency {dependency}"
  if let some dependency := required.find? (fun provider => !actual.contains provider) then
    return s!"missing required dependency {dependency}"
  if let some dependency := extra_imports.find? (fun provider => !actual.contains provider) then
    return s!"unused additional import {dependency}"
  if let some dependency := actual.find? (fun provider =>
      !required.contains provider && !extra_imports.contains provider) then
    return s!"undeclared additional dependency {dependency}"
  none
```
