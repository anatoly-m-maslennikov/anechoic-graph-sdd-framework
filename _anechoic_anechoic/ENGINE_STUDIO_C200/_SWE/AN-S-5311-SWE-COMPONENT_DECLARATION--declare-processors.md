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
  status: active
  version: 7
  updated_at: '2026-12-26T00:00:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5311@6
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

Before compiling any Canonical Model, Project Model, Project Structure,
Policies, Traits, or Architecture selection, record one attempt-specific build
basis for that build type. The basis has the exact selected Atom IDs and
versions and one deterministic hash over the exact ordered bytes of every
selected Formal source block for that build type. The processor records an
Atom-revision or prose-only provenance change even where the selected Formal
block bytes are unchanged; that change preserves the formal-source hash, not
the prior provenance record.

The full chain records its ordered stage source hashes—Canonical Model →
Project Model → Project Structure → Policies → Traits → Architecture—and a
precompile hash over that ordered list. A matching input/formal-source hash
alone never authorizes full-stage reuse: reuse additionally requires verified
compiler identity, settings identity, and matching verified upstream artifact
basis. This is a processor-wide normative build-basis requirement only. It
neither supplies a hash calculation proof nor integrates a compiler, storage,
or build execution.

The existing child access limits below describe the legacy endpoint path until
the owner-scoped regular endpoints and discovery are promoted together. They
do not authorize the new mode contracts to write the shared records. In
particular, this declaration's provenance types and guards describe the
pre-compilation admission seam only; they grant no shared-table writes, new
endpoint/API, storage, or runtime access.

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

## Formal Solution

```lean
import CanonExecutionMode

open Anechoic.Programmatic.Endpoint

namespace Processors.BuildProvenance

/-- The exact Active Atom selection is provenance, independently of whether
    its selected Formal bytes changed. -/
structure AtomRevisionPin where
  atom_id : String
  version : Nat
  deriving DecidableEq, Repr

/-- The source bytes are the selected Formal block exactly as supplied to the
    build-basis hash input.  This declaration represents that input; it does
    not implement the hash calculation. -/
structure FormalSourceBlock where
  block_type : String
  bytes : String
  deriving DecidableEq, Repr

inductive BuildType where
  | canonicalModel | projectModel | projectStructure | policies | traits | architecture
  deriving DecidableEq, Repr

/-- The fixed full precompile chain; order is itself part of the basis. -/
def stageOrder : List BuildType :=
  [.canonicalModel, .projectModel, .projectStructure, .policies, .traits, .architecture]

#guard stageOrder.length == 6
#guard stageOrder.head? == some .canonicalModel
#guard stageOrder.getLast? == some .architecture

/-- `formal_source_hash` is exactly one hash over the selected ordered Formal
    block bytes for this build type.  Its calculation is external evidence. -/
structure BuildBasis where
  mode : CanonExecutionMode.Mode
  build_type : BuildType
  selected_atoms : List AtomRevisionPin
  selected_formal_blocks : List FormalSourceBlock
  formal_source_hash : String
  deriving Repr

/-- An attempt is admitted and recorded before compilation begins; completion
    is a later state and cannot be inferred from admission. -/
inductive AttemptState where
  | recorded_before_compilation | compiling | completed | failed
  deriving DecidableEq, Repr

structure PrecompileAttempt where
  attempt_id : String
  basis : BuildBasis
  state : AttemptState
  deriving Repr

def is_recorded_before_compilation (attempt : PrecompileAttempt) : Bool :=
  attempt.state == .recorded_before_compilation

#guard is_recorded_before_compilation
  ⟨"attempt", ⟨.bootstrapFiles, .canonicalModel,
    [⟨"AN-S-example", 1⟩], [⟨"Formal Contract", "exact bytes"⟩], "hash"⟩,
    .recorded_before_compilation⟩

/-- Revision/prose changes remain provenance changes.  The formal code hash may
    remain the same only when the selected Formal bytes are unchanged. -/
structure ProvenanceChange where
  prior_atoms : List AtomRevisionPin
  current_atoms : List AtomRevisionPin
  selected_formal_bytes_unchanged : Bool
  formal_source_hash_preserved : Bool
  deriving Repr

def preserves_code_hash_only_for_unchanged_formal_bytes (change : ProvenanceChange) : Bool :=
  !change.formal_source_hash_preserved || change.selected_formal_bytes_unchanged

#guard preserves_code_hash_only_for_unchanged_formal_bytes
  ⟨[⟨"AN-S-example", 1⟩], [⟨"AN-S-example", 2⟩], true, true⟩

/-- Each stage contributes its own source hash.  `precompile_hash` is the one
    hash over these entries in `stageOrder`, represented rather than computed. -/
structure StageSourceHash where
  stage : BuildType
  formal_source_hash : String
  deriving DecidableEq, Repr

structure FullPrecompileBasis where
  stages : List StageSourceHash
  precompile_hash : String
  deriving Repr

def has_full_stage_chain (basis : FullPrecompileBasis) : Bool :=
  basis.stages.map (·.stage) == stageOrder && basis.stages.all (fun entry => !entry.formal_source_hash.isEmpty) &&
    !basis.precompile_hash.isEmpty

/-- Full-stage reuse is stricter than equal formal input hash: compiler,
    settings, and every upstream artifact must be independently verified. -/
structure ReuseVerification where
  candidate : FullPrecompileBasis
  prior : FullPrecompileBasis
  compiler_verified : Bool
  settings_verified : Bool
  upstream_artifacts_verified : Bool
  deriving Repr

def admits_full_stage_reuse (verification : ReuseVerification) : Bool :=
  has_full_stage_chain verification.candidate && has_full_stage_chain verification.prior &&
    verification.candidate.precompile_hash == verification.prior.precompile_hash &&
    verification.compiler_verified && verification.settings_verified &&
    verification.upstream_artifacts_verified

#guard !admits_full_stage_reuse
  ⟨⟨[], "same"⟩, ⟨[], "same"⟩, false, true, true⟩

end Processors.BuildProvenance
```
