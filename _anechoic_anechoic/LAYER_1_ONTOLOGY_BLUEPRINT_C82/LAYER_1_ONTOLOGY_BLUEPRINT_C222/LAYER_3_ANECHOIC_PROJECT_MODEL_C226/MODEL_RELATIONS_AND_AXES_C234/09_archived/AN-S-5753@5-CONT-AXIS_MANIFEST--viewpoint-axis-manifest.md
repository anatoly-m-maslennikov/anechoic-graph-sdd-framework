---
Atom Family: SPEC
Atom ID: AN-S-5753
Concern:
  Subject: Viewpoint
  Path: Graph/Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5753@4
  - AN-S-5753@1
  - AN-S-5753@2
  - AN-S-5753@3
State:
  Status: archived
  Version: 5
---

## Summary

Viewpoint Axis Manifest

## Meaning

Viewpoint classifies Specification and Model Project Config Atoms.
The canonical Ontology branches are `ONT/CONTINUANT` and `ONT/OCCURRENT`.
Their short forms `ONT/CONT` and `ONT/OCCU` select the same respective branches.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_general_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_project_config_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ontology_viewpoints : List String := ["ONT", "ONT/CONTINUANT", "ONT/OCCURRENT", "ONT/CONT", "ONT/OCCU"]

def viewpoint_axis : AxisManifest where
  name := "Viewpoint"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ([
    "SPEC",
    "SPEC//DES",
    "SPEC//DES//DOM",
    "SPEC//DES//DOM//CONTINUANT",
    "SPEC//DES//DOM//OCCURRENT",
    "SPEC//DES//IO",
    "SPEC//DES//IO//INBOUND",
    "SPEC//DES//IO//INBOUND//Inbound DTA",
    "SPEC//DES//IO//INBOUND//Public API",
    "SPEC//DES//IO//INBOUND//UI",
    "SPEC//DES//IO//INBOUND//UI//UX",
    "SPEC//DES//IO//INBOUND//UI//VIZ",
    "SPEC//DES//IO//OUTBOUND",
    "SPEC//DES//IO//OUTBOUND//Consumed API",
    "SPEC//DES//IO//OUTBOUND//Outbound DTA",
    "SPEC//SWE",
    "SPEC//SWE//DevOps",
    "SPEC//SWE//QA",
    "SPEC//SWE//SWD",
    "SPEC//SWE//SWD//DBT",
    "SPEC//SWE//SWD//Internal API",
    "SPEC//SWE//SWD//Internal API//IPC",
    "SPEC//SWE//SWD//SWA",
    "SPEC//SWE//SWD//SWCS",
    "SPEC//SYS"
  ] ++ ontology_viewpoints))
  applies_to := some [spec_atom_parent.source, project_config_atom_parent.source]

def viewpoint_parent : ModelRelationFact :=
  axis_model_parent viewpoint_axis axis.parent_fact.source

structure ViewpointBranch where
  root : String
  aliases : List String
  deriving DecidableEq, Repr

def ontology_viewpoint_branch : ViewpointBranch := ⟨"ONT", ["DOM", "SPEC//DES//DOM"]⟩
def continuant_viewpoint_branch : ViewpointBranch :=
  ⟨"ONT/CONTINUANT", ["ONT/CONT", "DOM/CONT", "SPEC//DES//DOM//CONTINUANT"]⟩
def occurrent_viewpoint_branch : ViewpointBranch :=
  ⟨"ONT/OCCURRENT", ["ONT/OCCU", "DOM/OCCU", "SPEC//DES//DOM//OCCURRENT"]⟩
def structure_viewpoint_branch : ViewpointBranch := ⟨"SWE", ["SPEC//SWE"]⟩

private def viewpoint_parts (path : String) : List String :=
  (path.replace "//" "/").splitOn "/"

def ViewpointBranch.admits (branch : ViewpointBranch) (viewpoint : String) : Bool :=
  let roots := (branch.root :: branch.aliases).map viewpoint_parts
  let path := viewpoint_parts viewpoint
  let declared := match (show Option (ValueRule String) from viewpoint_axis.value.rule) with
    | some (.closed_list values) => values.map viewpoint_parts
    | _ => []
  roots.any fun root =>
    let suffix := path.drop root.length
    root.isPrefixOf path &&
      roots.any (fun candidate => declared.contains (candidate ++ suffix))

end Anechoic.Model
```
