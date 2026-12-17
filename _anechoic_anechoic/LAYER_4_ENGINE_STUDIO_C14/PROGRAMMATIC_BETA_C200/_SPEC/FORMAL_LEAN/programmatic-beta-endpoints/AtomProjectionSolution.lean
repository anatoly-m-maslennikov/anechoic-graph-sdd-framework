import AnechoicLoadSolution
import AtomProjection

namespace Anechoic.AtomPublication

open FormalSpec Anechoic.Foreground
open Anechoic.AnechoicLoad (StagedAtom StagingCommit)
open Anechoic.LocalDatabase (Connection CommitReceipt)
open Anechoic.Programmatic (RuntimeScope)
open Anechoic.Programmatic.Endpoint (AtomProjectionRequest AtomProjectionCommit)

structure ProjectionInput where
  request : AtomProjectionRequest
  staged : StagingCommit

structure ProjectionSnapshot where
  request : AtomProjectionRequest
  rows : List StagedAtom
  model : Lean.Json
  resolved_templates : Lean.Json

structure ProjectionRows where
  generation : String
  parsed_atoms : List Lean.Json
  parsed_relations : List Lean.Json
  parse_issues : List Lean.Json
  published_atoms : List Lean.Json

structure ProjectionCommit where
  private mk ::
  publication : AtomProjectionCommit
  database_commit : CommitReceipt

structure ProjectionPorts where
  read : Connection .ro → AtomProjectionRequest → Except (CallError Failure) ProjectionSnapshot
  validate_and_project : ProjectionSnapshot → Except (CallError Failure) ProjectionRows
  writes : WritePort (AtomProjectionRequest × ProjectionRows)

def access : Api.Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := ["anechoic_loader.stg_atoms", "canon.mrt_model", "canon.mrt_resolved_templates"]
  db.rw := ["atom_processor.int_parsed_atoms", "atom_processor.int_parsed_atom_relations",
    "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"]

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "publish_atoms_and_relations" ProjectionInput
  output := PipelineReply ProjectionCommit
  typed_errors := PipelineReply.typed_errors ProjectionCommit
  side_effects := .from_access (.db .rw)

def solution_type (contract : Api.IpcContract access) : Type :=
  ProjectDatabase → Connection .ro → ProjectionPorts → String → contract.input.parameters → contract.output

def admits_projection (database : ProjectDatabase) (reader : Connection .ro) (input : ProjectionInput) : Bool :=
  let request := input.request
  let receipt := input.staged.batch_commit.receipt
  request.scope == database.scope && request.scope == receipt.scope && receipt.loader == .anechoic &&
    request.anechoicGeneration == receipt.generation && !request.anechoicGeneration.trimAscii.isEmpty &&
    !request.jobId.trimAscii.isEmpty && !request.model.trimAscii.isEmpty && !request.manifest.trimAscii.isEmpty &&
    (!request.bootstrapVersion.isSome || receipt.phase == .foreground) &&
    input.staged.database_commit.connection == database.writer &&
    input.staged.database_commit.transaction_id == input.staged.attempt_id ++ "/stage" &&
    !input.staged.database_commit.commit_id.isEmpty &&
    reader.matches database.writer.database database.writer.server_instance &&
    reader.connection_id != database.writer.connection_id

def read_snapshot (reader : Connection .ro) (ports : ProjectionPorts) (request : AtomProjectionRequest)
    (trace : String) : PipelineReply ProjectionSnapshot :=
  match ports.read reader request with
  | .error error => .failure (required_step_error trace error)
  | .ok snapshot =>
    if snapshot.request == request then .ok snapshot
    else .failure (.internal_error .wrong_snapshot trace)

def project_atoms (ports : ProjectionPorts) (snapshot : ProjectionSnapshot) (trace : String) :
    PipelineReply ProjectionRows :=
  match ports.validate_and_project snapshot with
  | .error error => .failure (required_step_error trace error)
  | .ok projected =>
    if projected.generation.trimAscii.isEmpty then .failure (.internal_error .projection_failed trace)
    else .ok projected

def commit_projection (database : ProjectDatabase) (ports : ProjectionPorts) (request : AtomProjectionRequest)
    (projected : ProjectionRows) (trace : String) : PipelineReply ProjectionCommit :=
  (submit_write ports.writes database trace (request.jobId ++ "/projection") (request, projected)).and_then fun committed =>
    .ok ⟨⟨request, .atomProjection, projected.generation⟩, committed⟩

end Anechoic.AtomPublication
