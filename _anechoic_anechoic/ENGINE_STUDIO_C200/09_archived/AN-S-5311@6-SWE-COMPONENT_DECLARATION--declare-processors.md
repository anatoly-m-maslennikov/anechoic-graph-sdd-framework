---
atom_family: SPEC
atom_id: AN-S-5311
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: archived
  version: 6
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5311@5
---

## Summary

Declare Processors

## Purpose

Turn staged Project inputs into queryable data and publish the Model, Structure, and Formal Spec.

**Canon runs end to end in either mode.** Select one mode explicitly before
admission; Model → Structure → Formal Spec all use the same mode and project
basis. Reuse the same validation and compilation for equivalent admitted
inputs, independent of transport.

- **Bootstrap (files):** use an admitted workspace on disk; read declarations
  and matching upstream artifacts from it and publish Model/Templates,
  Structure, and Formal Spec artifacts to it. Return local diagnostics.
  This path has no Project DB authority, DB writes, or DB commit receipts.
- **Regular (database):** use one admitted Project Runtime/database; read
  committed inputs and matching upstream publications from that database.
  Each builder publishes only under its own issued writer and commits its
  output and applied hashes atomically. Runtime only reads the applied hashes.

Refuse mixed sources and destinations, foreign workspace or database scopes,
and mismatched upstream bases. No automatic fallback or replay after uncertain
DB settlement. Installing a shipped image Model (EP37) is a separate startup
operation, not a build mode, a transport switch, or a seed of all local Canon
artifacts into the database.

The existing child access limits below describe the legacy endpoint path until
the owner-scoped regular endpoints and discovery are promoted together. They
do not authorize the new mode contracts to write the shared records.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C204"
  parent := "C200"
  name := "Processors"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
  order_number := some 4
  execution := some "In-Process"
```

## Formal Access

```lean
import C200
import Manifest
import CompleteInventory
import ParentChildContracts
import PipelineDataFlow
import CanonExecutionMode

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

namespace Processors.Contract
def access := (Anechoic.Programmatic.manifest .processors).contract.access
end Processors.Contract
```

## Formal Contract

```lean
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

namespace Processors.Contract



def componentAPI := activeComponentInventory .processors

def admitsCanonPipeline := CanonExecutionMode.admitsPipeline

def canonModeWrites := CanonExecutionMode.dbWrites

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
