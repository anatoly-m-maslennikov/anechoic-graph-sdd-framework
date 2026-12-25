---
atom_family: SPEC
atom_id: AN-S-5311
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SWE
state:
  status: archived
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Declare Processors

## Purpose

Turn staged Project inputs into queryable data and publish the Model, Structure, and Formal Spec.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C204"
  parent := "C200"
  name := "Processors"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
```

## Formal Contract

```lean
import C200
import Manifest
import CompleteInventory
import ParentChildContracts
import PipelineDataFlow

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

namespace Processors.Contract

def access := (Anechoic.Programmatic.manifest .processors).contract.access

def componentAPI := activeComponentInventory .processors

private def canon_builder_access_limit (child_id : String) (builder : Component) :
    FormalSpec.Api.ChildAccessLimit where
  parent := "C204"
  child := child_id
  ceiling := {
    imports := [.db_adapter .ro, .db_adapter .rw]
    db.ro := canonInputs builder
    db.rw := canonOutputs builder ++ canonRecords }

def project_model_access_limit := canon_builder_access_limit "C213" .projectModel
def project_structure_access_limit := canon_builder_access_limit "C214" .projectStructure
def formal_spec_access_limit := canon_builder_access_limit "C215" .architecture

def atom_projection_access_limit : FormalSpec.Api.ChildAccessLimit where
  parent := "C204"
  child := "C217"
  ceiling := {
    imports := [.db_adapter .ro, .db_adapter .rw]
    db.ro := ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_load_attempts", "canon.mrt_model", "canon.mrt_resolved_templates",
      "atom_processor.int_parsed_atoms", "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"]
    db.rw := ["atom_processor.int_parsed_atoms", "atom_processor.int_parsed_atom_relations",
      "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"]
    db.definitions := [.table "atom_processor.mrt_atoms", .view "atom_processor.mrt_current_hashes"] }

end Processors.Contract
```
