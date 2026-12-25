import PrepareSchemaSolution
import OwnedSchemaAdmission

namespace Anechoic.SchemaInstallation.Owned

open FormalSpec Anechoic.Foreground Anechoic.Programmatic
open Anechoic.SchemaInstallation (InstalledCatalog ObjectDefinition PrepareRequest)
open Anechoic.LocalDatabase (SqlStatement TransactionRequest DatabaseReply CommitReceipt)

structure PrepareOwned where
  schema : PrepareRequest
  ownership : Request

structure PreparedOwner where
  request : PrepareOwned
  objects : List Endpoint.DataObject
  database_commit : CommitReceipt

def access : Api.Access := Anechoic.SchemaInstallation.access

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "prepare_schema" PrepareOwned
  output := PipelineReply PreparedOwner
  typed_errors := PipelineReply.typed_errors PreparedOwner
  side_effects := .database_request .commit_transaction

/-- The installed (trusted) image bundle is separate from request declarations.
    Only the component's fixed definitions are applied, even in a shared schema. -/
def verifyBasisFor (mode : CatalogMode) (database : ProjectDatabase) (trusted : TrustedCaller)
    (installed : InstalledCatalog) (request : PrepareOwned) : Bool :=
  admitsFor mode trusted request.ownership &&
    Anechoic.SchemaInstallation.admits_installation database installed request.schema &&
    request.ownership.projectId == database.scope.project && request.ownership.writer.identity == database.writer.connection_id

private def quote (value : String) : String := "'" ++ value.replace "'" "''" ++ "'"

private def verifyObject (definition : ObjectDefinition) : SqlStatement :=
  let (kind, source, column) := if definition.object.isView then ("view", "duckdb_views()", "view_name")
    else ("table", "duckdb_tables()", "table_name")
  ⟨"SELECT CASE WHEN count(*) = 1 AND coalesce(bool_and(sql = " ++ quote definition.reflected_sql ++
    "),false) THEN true ELSE error('Owner " ++ kind ++ " definition differs') END FROM " ++ source ++ " " ++
    "WHERE database_name = current_database() AND schema_name || '.' || " ++ column ++ " = " ++
    quote definition.object.qualifiedName ++ ";", []⟩

def planFor (mode : CatalogMode) (installed : InstalledCatalog) (owner : String) : Except String (List SqlStatement) := do
  let expected := objectsFor mode owner
  let selected := installed.definitions.filter (fun entry => expected.contains entry.object)
  unless !expected.isEmpty && selected.length == expected.length &&
      expected.all (fun object => selected.any (·.object == object)) &&
      selected.all (fun entry => !entry.statement.trimAscii.isEmpty && !entry.reflected_sql.trimAscii.isEmpty) do
    throw "Missing, duplicate, or invalid owner DDL"
  let schemas := (expected.map (·.owner.schema)).eraseDups
  let ordered := selected.filter (! ·.object.isView) ++ selected.filter (·.object.isView)
  return schemas.map (fun schema => ⟨"CREATE SCHEMA IF NOT EXISTS " ++ schema ++ ";", []⟩) ++
    ordered.map (fun entry => ⟨entry.statement, []⟩) ++ ordered.map verifyObject

def prepareFor (mode : CatalogMode) (database : ProjectDatabase) (trusted : TrustedCaller)
    (installed : InstalledCatalog) (commit : TransactionRequest → DatabaseReply CommitReceipt)
    (trace : String) (request : PrepareOwned) : PipelineReply PreparedOwner :=
  if !verifyBasisFor mode database trusted installed request then
    .failure (.invalid_input "Expected one admitted schema owner")
  else match planFor mode installed request.ownership.ownerComponentId with
    | .ok (first :: rest) =>
      let transaction_id := request.schema.invocation_id ++ "/schema"
      let transaction : TransactionRequest := ⟨database.writer, transaction_id, first, rest⟩
      (submit_transaction commit database trace transaction_id transaction).and_then fun receipt =>
        .ok ⟨request, objectsFor mode request.ownership.ownerComponentId, receipt⟩
    | _ => .failure (.internal_error .invalid_schema_bundle trace)

def verifyBasis := verifyBasisFor .startup

def plan := planFor .startup

def prepare := prepareFor .startup

def solution_type (contract : Api.IpcContract access) : Type :=
  ProjectDatabase → TrustedCaller → InstalledCatalog → (TransactionRequest → DatabaseReply CommitReceipt) → String →
    contract.input.parameters → contract.output

end Anechoic.SchemaInstallation.Owned
