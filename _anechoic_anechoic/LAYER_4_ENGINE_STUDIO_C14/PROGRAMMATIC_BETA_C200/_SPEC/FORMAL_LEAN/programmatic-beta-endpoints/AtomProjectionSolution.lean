import AnechoicLoadSolution
import AtomProjection
import AtomProjectionCommands

namespace Anechoic.AtomPublication

open FormalSpec Anechoic.Foreground
open Anechoic.AnechoicLoad (StagingCommit)
open Anechoic.Programmatic (StagingReceipt)
open Anechoic.LocalDatabase (Connection CommitReceipt)
open Anechoic.Programmatic (RuntimeScope)
open Anechoic.Programmatic.Endpoint (AtomProjectionRequest AtomProjectionCommit DataObject atomPublicationCatalog)

structure ProjectionInput where
  request : AtomProjectionRequest
  staged : StagingCommit

/-- Receive only the Model and Template metadata, the catalog definition, and receipts. -/
structure ProjectionBasis where
  request : AtomProjectionRequest
  staged_generation : String
  model_basis : String
  templates_basis : String
  entities : List Anechoic.Model.CompiledEntity
  templates : List ProjectionTemplate
  staging_commit : CommitReceipt
  installed : Option InstalledProjection

structure ProjectionCommit where
  private mk ::
  publication : AtomProjectionCommit
  objects : List DataObject
  database_commit : CommitReceipt

structure ProjectionPorts where
  read_basis : Connection .ro → StagingCommit → AtomProjectionRequest → Except (CallError Failure) ProjectionBasis
  compile_sql : ProjectionBasis → StagingReceipt → ProjectionMode → Except String ProjectionSqlProgram
  commit : LocalDatabase.TransactionRequest → LocalDatabase.DatabaseReply CommitReceipt

def access : Api.Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_load_attempts", "canon.mrt_model", "canon.mrt_resolved_templates",
    "atom_processor.int_parsed_atoms", "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"]
  db.rw := ["atom_processor.int_parsed_atoms", "atom_processor.int_parsed_atom_relations",
    "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"]
  db.definitions := [.table "atom_processor.mrt_atoms", .view "atom_processor.mrt_current_hashes"]

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "publish_atoms_and_relations" ProjectionInput
  output := PipelineReply ProjectionCommit
  typed_errors := PipelineReply.typed_errors ProjectionCommit
  side_effects := .from_access (.db .rw)
  schema_effects := access.db.definitions

def solution_type (contract : Api.IpcContract access) : Type :=
  ProjectDatabase → Connection .ro → ProjectionPorts → String → contract.input.parameters → contract.output

def admits_projection (database : ProjectDatabase) (reader : Connection .ro) (input : ProjectionInput) : Bool :=
  let request := input.request
  let receipt := input.staged.batch_commit.receipt
  request.scope == database.scope && request.scope == receipt.scope && receipt.loader == .anechoic &&
    request.anechoicGeneration == receipt.generation && !request.anechoicGeneration.trimAscii.isEmpty &&
    !request.jobId.trimAscii.isEmpty && !request.model.trimAscii.isEmpty && !request.manifest.trimAscii.isEmpty &&
    (!request.bootstrapVersion.isSome || receipt.phase == .foreground) &&
    input.staged.database_commit.connection.matches database.writer.database database.writer.server_instance &&
    input.staged.database_commit.connection.connection_id != database.writer.connection_id &&
    database.writer.matches database.writer.database database.writer.server_instance &&
    input.staged.database_commit.transaction_id == input.staged.attempt_id ++ "/stage" &&
    !input.staged.database_commit.commit_id.isEmpty &&
    reader.matches database.writer.database database.writer.server_instance &&
    reader.connection_id != database.writer.connection_id &&
    reader.connection_id != input.staged.database_commit.connection.connection_id

def read_basis (reader : Connection .ro) (ports : ProjectionPorts) (input : ProjectionInput)
    (trace : String) : PipelineReply ProjectionBasis :=
  let request := input.request
  match ports.read_basis reader input.staged request with
  | .error error => .failure (required_step_error trace error)
  | .ok basis =>
    let committed := input.staged.database_commit
    let retained := basis.staging_commit
    if basis.request == request && basis.staged_generation == request.anechoicGeneration &&
        retained.connection == committed.connection && retained.transaction_id == committed.transaction_id &&
        retained.commit_id == committed.commit_id &&
        basis.model_basis == request.model && basis.templates_basis == request.model then .ok basis
    else .failure (.internal_error .wrong_snapshot trace)

def prepare_projection (ports : ProjectionPorts) (input : ProjectionInput) (basis : ProjectionBasis)
    (trace : String) : PipelineReply (String × List LocalDatabase.SqlStatement) :=
  let staging := input.staged.batch_commit.receipt
  let columns_and_mode := do
    let columns ← Schema.columns basis.entities (basis.templates.flatMap ProjectionTemplate.column_headings)
    let mode ← projection_mode (Schema.create_table columns) basis.model_basis staging basis.installed
    return (columns, mode)
  match columns_and_mode with
  | .error diagnostic => .failure (.internal_error (.projection_shape diagnostic) trace)
  | .ok (columns, mode) =>
    match ports.compile_sql basis staging mode with
    | .error diagnostic => .failure (.internal_error (.projection_rule_unavailable diagnostic) trace)
    | .ok program =>
      let retained : RetainedStage := ⟨input.staged.attempt_id, staging.generation, basis.staging_commit.commit_id⟩
      match projection_statements columns basis.model_basis retained mode program basis.templates with
      | .error diagnostic => .failure (.internal_error (.projection_shape diagnostic) trace)
      | .ok statements => .ok (program.generation, statements)

def commit_projection (database : ProjectDatabase) (ports : ProjectionPorts) (request : AtomProjectionRequest)
    (plan : String × List LocalDatabase.SqlStatement) (trace : String) : PipelineReply ProjectionCommit :=
  let transaction_id := request.jobId ++ "/projection"
  match plan with
  | (_, []) => .failure (.internal_error .projection_failed trace)
  | (generation, first :: rest) =>
    (submit_transaction ports.commit database trace transaction_id
      ⟨database.writer, transaction_id, first, rest⟩).and_then fun committed =>
      .ok ⟨⟨request, .atomProjection, generation⟩, atomPublicationCatalog, committed⟩

end Anechoic.AtomPublication
