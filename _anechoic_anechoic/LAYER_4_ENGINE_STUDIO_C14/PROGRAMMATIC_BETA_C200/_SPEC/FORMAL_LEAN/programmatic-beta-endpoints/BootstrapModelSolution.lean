import PrepareSchemaSolution
import EntryManifest

namespace Anechoic.BootstrapModel

open FormalSpec Anechoic.Foreground
open Anechoic.LocalDatabase (CommitReceipt Connection SqlStatement)
open Anechoic.SchemaInstallation (InstalledSchema)
open Anechoic.Programmatic (InstalledFramework RuntimeScope)
open Anechoic.Programmatic.Endpoint (acceptsStageOneSchema)

structure BootstrapRequest where
  scope : RuntimeScope
  invocation_id : String
  framework_version : String
  model_pin : String
  deriving DecidableEq

-- The installed package supplies both payloads and the pin over that same bundle.
structure InstalledModel where
  framework_version : String
  model_pin : String
  model : Lean.Json
  templates : Lean.Json

structure BootstrapCommit where
  private mk ::
  request : BootstrapRequest
  schema_transaction_id : String
  schema_commit_id : String
  database_commit : CommitReceipt

def access : Api.Access where
  imports := [.db_adapter .rw]
  db.rw := ["canon.mrt_model", "canon.mrt_resolved_templates"]

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "bootstrap_model" BootstrapRequest
  output := PipelineReply BootstrapCommit
  typed_errors := PipelineReply.typed_errors BootstrapCommit
  side_effects := .from_access (.db .rw)

def solution_type (contract : Api.IpcContract access) : Type :=
  ProjectDatabase → InstalledFramework → InstalledSchema → InstalledModel → WritePort InstalledModel →
    String → contract.input.parameters → contract.output

def admits_request (database : ProjectDatabase) (installed : InstalledFramework) (request : BootstrapRequest) : Bool :=
  request.scope == database.scope && request.framework_version == installed.version &&
    request.model_pin == installed.bootstrapModel &&
    [request.invocation_id, request.framework_version, request.model_pin].all (fun field => !field.trimAscii.isEmpty)

def admits_publication (database : ProjectDatabase) (installed : InstalledFramework)
    (schema : InstalledSchema) (bundle : InstalledModel) : Bool :=
  schema.request.scope == database.scope && schema.request.schema_version == installed.schemaVersion &&
    schema.database_commit.connection == database.writer && !schema.database_commit.commit_id.isEmpty &&
    schema.database_commit.transaction_id == schema.request.invocation_id ++ "/schema" &&
    acceptsStageOneSchema schema.objects && bundle.framework_version == installed.version &&
    bundle.model_pin == installed.bootstrapModel

def publish_installed_model (database : ProjectDatabase) (schema : InstalledSchema)
    (bundle : InstalledModel) (writer : WritePort InstalledModel) (request : BootstrapRequest)
    (trace : String) : PipelineReply BootstrapCommit :=
  (submit_write writer database trace (request.invocation_id ++ "/bootstrap") bundle).and_then fun committed =>
    .ok ⟨request, schema.database_commit.transaction_id, schema.database_commit.commit_id, committed⟩

/-- The committed Model basis is absent only before initialization. -/
def startup_model_query : SqlStatement :=
  ⟨"SELECT basis FROM canon.mrt_model", []⟩

abbrev ReadStartupModel := Connection .ro → SqlStatement → PipelineReply (Option String)

structure StartupModel where
  private mk ::
  scope : RuntimeScope
  schema_commit : CommitReceipt
  model_pin : String

def ensure_project_model (database : ProjectDatabase) (reader : Connection .ro) (schema : InstalledSchema)
    (trace : String) (read : ReadStartupModel) (publish_bootstrap : Unit → PipelineReply BootstrapCommit) :
    PipelineReply StartupModel :=
  let basis := fun pin => StartupModel.mk database.scope schema.database_commit pin
  if !reader.matches database.writer.database database.writer.server_instance ||
      reader.connection_id == database.writer.connection_id || schema.request.scope != database.scope ||
      schema.database_commit.connection != database.writer then
    .failure (.internal_error .wrong_snapshot trace)
  else (read reader startup_model_query).and_then fun current =>
    match current with
    | some pin =>
      if pin.trimAscii.isEmpty then .failure (.internal_error .wrong_snapshot trace)
      else .ok (basis pin)
    | none => (publish_bootstrap ()).and_then fun committed =>
      if committed.request.scope == database.scope && committed.database_commit.connection == database.writer &&
          committed.schema_commit_id == schema.database_commit.commit_id &&
          committed.schema_transaction_id == schema.database_commit.transaction_id then
        .ok (basis committed.request.model_pin)
      else .failure (.internal_error .wrong_snapshot trace)

end Anechoic.BootstrapModel
