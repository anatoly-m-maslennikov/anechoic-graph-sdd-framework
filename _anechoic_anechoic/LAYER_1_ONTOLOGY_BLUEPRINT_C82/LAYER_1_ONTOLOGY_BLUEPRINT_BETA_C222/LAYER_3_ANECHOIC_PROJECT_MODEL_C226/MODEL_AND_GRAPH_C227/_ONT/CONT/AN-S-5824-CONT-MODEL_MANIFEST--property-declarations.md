---
Atom Family: SPEC
Atom ID: AN-S-5824
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5824@3
  - AN-S-5824@2
  - AN-S-5824@1
State:
  Status: active
  Version: 4
---

## Summary

Property Declarations

## Meaning

Declare named Properties and their Model rules. A parent Property can supply the allowed names of its children.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_graph_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

structure PropertyRef where
  node : Option NodeRef
  path : List String
  deriving DecidableEq

def PropertyRef.child (owner : PropertyRef) (name : String) : PropertyRef :=
  ⟨owner.node, owner.path ++ [name]⟩

structure Property where
  name : String

def exactly (count : Nat) : Cardinality := ⟨count, some count⟩

inductive PropertyOwner where
  | node (ref : NodeRef)
  | property (ref : PropertyRef)
  deriving DecidableEq

inductive PropertySubject where
  | owned (owner : PropertyOwner)
  | global
  deriving DecidableEq

inductive ChildPropertyNames where
  | relation_catalog
  | closed_list (names : List String)
  deriving DecidableEq

structure PropertyFormula (Output : Type) where
  input : Type
  evaluate : input → Output

structure PropertyManifest where
  property : Property
  authority : String
  subject : PropertySubject
  cardinality : Cardinality := ⟨0, some 1⟩
  value : ValueDeclaration
  formula : Option (PropertyFormula value.format) := none
  after : Option PropertyRef := none
  child_names : Option ChildPropertyNames := none

structure AllowedValue (property : PropertyManifest) where
  value : property.value.format
  open_list : property.value.rule = some .open_list

def PropertyManifest.base (manifest : PropertyManifest) : Anechoic.AbstractModel.Property PropertySubject :=
  ⟨manifest.property.name, manifest.subject, manifest.value.format, manifest.value.cardinality⟩

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def PropertyManifest.ref (manifest : PropertyManifest) : PropertyRef :=
  match manifest.subject with
  | .global => ⟨none, [manifest.property.name]⟩
  | .owned (.node node) => ⟨some node, [manifest.property.name]⟩
  | .owned (.property owner) => owner.child manifest.property.name

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

instance : Coe PropertyRef PropertySubject where
  coe ref := .owned (.property ref)

def PropertySubject.path : PropertySubject → List String
  | .owned (.property ref) => ref.path
  | .owned (.node _) | .global => []

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def property_parent : ModelRelationFact :=
  ⟨"Property", is_contained_by, "Graph"⟩

end Anechoic.Model
```
