import ForegroundTransactions

namespace Anechoic.SchemaInstallation

open FormalSpec Anechoic.Foreground
open Anechoic.LocalDatabase (CommitReceipt)
open Anechoic.Programmatic (RuntimeScope)
open Anechoic.Programmatic.Endpoint (DataObject acceptsSchema)

structure TableDefinition where
  object : DataObject
  statement : String

-- Engine Runtime supplies the installed framework bundle. The request supplies its pin.
structure InstalledCatalog where
  schema_version : String
  basis : String
  definitions : List TableDefinition

structure PrepareRequest where
  scope : RuntimeScope
  invocation_id : String
  schema_version : String
  catalog_basis : String
  deriving DecidableEq

structure InstalledSchema where
  private mk ::
  request : PrepareRequest
  objects : List DataObject
  database_commit : CommitReceipt

def access : Api.Access where
  imports := [.db_adapter .rw]
  db.request_effects := [.commit_transaction]

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "prepare_schema" PrepareRequest
  output := PipelineReply InstalledSchema
  typed_errors := PipelineReply.typed_errors InstalledSchema
  side_effects := .database_request .commit_transaction

def solution_type (contract : Api.IpcContract access) : Type :=
  ProjectDatabase → InstalledCatalog → WritePort InstalledCatalog → String →
    contract.input.parameters → contract.output

def admits_installation (database : ProjectDatabase) (installed : InstalledCatalog)
    (request : PrepareRequest) : Bool :=
  request.scope == database.scope && request.schema_version == installed.schema_version &&
    request.catalog_basis == installed.basis &&
    [request.invocation_id, request.catalog_basis, request.schema_version].all (fun field => !field.trimAscii.isEmpty)

def validate_catalog (catalog : InstalledCatalog) (trace : String) : PipelineReply InstalledCatalog :=
  if acceptsSchema (catalog.definitions.map (·.object)) &&
      catalog.definitions.all (fun entry => !entry.statement.trimAscii.isEmpty) then .ok catalog
  else .failure (.internal_error .invalid_schema_bundle trace)

def commit_catalog (database : ProjectDatabase) (writer : WritePort InstalledCatalog) (request : PrepareRequest)
    (catalog : InstalledCatalog) (trace : String) : PipelineReply InstalledSchema :=
  (submit_write writer database trace (request.invocation_id ++ "/schema") catalog).and_then fun committed =>
    .ok ⟨request, catalog.definitions.map (·.object), committed⟩

end Anechoic.SchemaInstallation
