import AnechoicLoadSolution
import AtomProjection
import AtomProjectionCommands
import AtomRevisionPolicy

namespace Anechoic.AtomPublication

open FormalSpec Anechoic.Foreground
open Anechoic.AnechoicLoad (StagedAtom StagingCommit)
open Anechoic.LocalDatabase (Connection CommitReceipt)
open Anechoic.Programmatic (RuntimeScope)
open Anechoic.Programmatic.Endpoint (AtomProjectionRequest AtomProjectionCommit DataObject atomPublicationCatalog)

structure ProjectionInput where
  request : AtomProjectionRequest
  staged : StagingCommit

structure ProjectionSnapshot where
  request : AtomProjectionRequest
  staged_generation : String
  model_basis : String
  templates_basis : String
  rows : List StagedAtom
  entities : List Anechoic.Model.CompiledEntity
  template_sections : List String

structure ProjectionCommit where
  private mk ::
  publication : AtomProjectionCommit
  objects : List DataObject
  database_commit : CommitReceipt

structure ProjectionPorts where
  read : Connection .ro → AtomProjectionRequest → Except (CallError Failure) ProjectionSnapshot
  validate_and_project : ProjectionSnapshot → Except (CallError Failure) ProjectionRows
  commit : LocalDatabase.TransactionRequest → LocalDatabase.DatabaseReply CommitReceipt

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
    if snapshot.request == request && snapshot.staged_generation == request.anechoicGeneration &&
        snapshot.model_basis == request.model && snapshot.templates_basis == request.model then .ok snapshot
    else .failure (.internal_error .wrong_snapshot trace)

private def PublishedAtom.matches_source (atom : PublishedAtom) (snapshot : ProjectionSnapshot) : Bool :=
  let id := (header_value atom.header Anechoic.Model.Atom.Header.Identity.id.ref.path).bind Lean.Json.getStr?
  let version := (header_value atom.header Anechoic.Model.Atom.Header.Revision.version.ref.path).bind Lean.Json.getNat?
  id.toOption == some atom.id && version.toOption == some atom.version &&
    !atom.id.trimAscii.isEmpty && Anechoic.Programmatic.Endpoint.AtomPolicy.validVersion atom.version &&
    snapshot.rows.any (fun source => source.filepath == atom.path && source.filename == atom.name &&
      source.header == atom.header && source.content == atom.content)

private def ParsedAtom.matches_published (parsed : ParsedAtom) (published : PublishedAtom) : Bool :=
  parsed.id == published.id && parsed.version == published.version && parsed.path == published.path &&
    parsed.formal_sections.getObj?.isOk &&
    (header_value published.header Anechoic.Model.Atom.Header.relations.ref.path).toOption == some parsed.relations &&
    parsed.relations.getObj?.isOk && parsed.valid_targets

private def matches_parsed_revisions (rows : ProjectionRows) : Bool :=
  let keys := rows.parsed_atoms.map (fun atom => (atom.id, atom.version))
  keys.eraseDups.length == keys.length && rows.published_atoms.length == keys.length &&
    (rows.published_atoms.map (fun atom => (atom.id, atom.version))).eraseDups.length == keys.length &&
    rows.parsed_atoms.all (fun parsed => rows.published_atoms.any parsed.matches_published)

private def covers_snapshot (rows : ProjectionRows) (snapshot : ProjectionSnapshot) : Bool :=
  let paths := snapshot.rows.map (·.filepath)
  rows.parse_issues.all (fun issue => paths.contains issue.path &&
    !issue.code.trimAscii.isEmpty && !issue.message.trimAscii.isEmpty) &&
  paths.all (fun path => rows.published_atoms.any (·.path == path) || rows.parse_issues.any (·.path == path))

def project_atoms (ports : ProjectionPorts) (snapshot : ProjectionSnapshot) (trace : String) :
    PipelineReply ProjectionRows :=
  match ports.validate_and_project snapshot with
  | .error error => .failure (required_step_error trace error)
  | .ok projected =>
    if projected.generation.trimAscii.isEmpty || !projected.published_atoms.all (·.matches_source snapshot) ||
      !matches_parsed_revisions projected || !covers_snapshot projected snapshot then
      .failure (.internal_error .projection_failed trace)
    else .ok projected

def commit_projection (database : ProjectDatabase) (ports : ProjectionPorts) (snapshot : ProjectionSnapshot)
    (projected : ProjectionRows) (trace : String) : PipelineReply ProjectionCommit :=
  let request := snapshot.request
  let transaction_id := request.jobId ++ "/projection"
  match projection_statements snapshot.model_basis snapshot.entities snapshot.template_sections projected with
  | .error diagnostic => .failure (.internal_error (.projection_shape diagnostic) trace)
  | .ok [] => .failure (.internal_error .projection_failed trace)
  | .ok (first :: rest) =>
    (submit_transaction ports.commit database trace transaction_id
      ⟨database.writer, transaction_id, first, rest⟩).and_then fun committed =>
      .ok ⟨⟨request, .atomProjection, projected.generation⟩, atomPublicationCatalog, committed⟩

end Anechoic.AtomPublication
