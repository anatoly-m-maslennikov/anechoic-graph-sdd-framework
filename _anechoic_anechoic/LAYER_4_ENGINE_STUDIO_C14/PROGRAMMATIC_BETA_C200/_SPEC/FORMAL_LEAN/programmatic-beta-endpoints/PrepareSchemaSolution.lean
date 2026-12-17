import ForegroundTransactions

namespace Anechoic.SchemaInstallation

open FormalSpec Anechoic.Foreground
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply SqlStatement TransactionRequest)
open Anechoic.Programmatic (RuntimeScope)
open Anechoic.Programmatic.Endpoint (DataObject stageOneStartupCatalog atomPublicationCatalog)

structure ObjectDefinition where
  object : DataObject
  statement : String
  reflected_sql : String

-- Engine Runtime supplies the installed framework bundle. The request supplies its pin.
structure InstalledCatalog where
  schema_version : String
  basis : String
  definitions : List ObjectDefinition

structure ValidatedCatalog where
  private mk ::
  catalog : InstalledCatalog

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
  ProjectDatabase → InstalledCatalog → (TransactionRequest → DatabaseReply CommitReceipt) → String →
    contract.input.parameters → contract.output

def admits_installation (database : ProjectDatabase) (installed : InstalledCatalog)
    (request : PrepareRequest) : Bool :=
  request.scope == database.scope && request.schema_version == installed.schema_version &&
    request.catalog_basis == installed.basis &&
    [request.invocation_id, request.catalog_basis, request.schema_version].all (fun field => !field.trimAscii.isEmpty)

def validate_catalog (catalog : InstalledCatalog) (trace : String) : PipelineReply ValidatedCatalog :=
  if catalog.definitions.map (·.object) == stageOneStartupCatalog &&
      catalog.definitions.all (fun entry =>
        !entry.statement.trimAscii.isEmpty && !entry.reflected_sql.trimAscii.isEmpty) then .ok ⟨catalog⟩
  else .failure (.internal_error .invalid_schema_bundle trace)

private def sql_literal (value : String) : String :=
  "'" ++ value.replace "'" "''" ++ "'"

private def compare_catalog (definitions : List ObjectDefinition) (schemas : List String) : SqlStatement :=
  let schema_filter := " WHERE database_name = current_database() AND schema_name IN (" ++
    String.intercalate ", " (schemas.map sql_literal) ++ ")"
  let managed := atomPublicationCatalog.map fun object =>
    "(" ++ sql_literal object.qualifiedName ++ ", " ++ sql_literal (if object.isView then "view" else "table") ++ ")"
  let values := definitions.map fun entry =>
    "(" ++ String.intercalate ", " ([entry.object.qualifiedName,
      if entry.object.isView then "view" else "table", entry.reflected_sql].map sql_literal) ++ ")"
  ⟨"WITH expected(name, kind, definition) AS (VALUES " ++ String.intercalate ", " values ++
    "), managed(name, kind) AS (VALUES " ++ String.intercalate ", " managed ++
    "), all_owned AS (" ++
    "SELECT schema_name || '.' || table_name, 'table', sql FROM duckdb_tables()" ++ schema_filter ++
    " UNION ALL SELECT schema_name || '.' || view_name, 'view', sql FROM duckdb_views()" ++ schema_filter ++
    "), observed AS (SELECT * FROM all_owned AS object(name, kind, definition) " ++
    "WHERE NOT EXISTS (SELECT 1 FROM managed WHERE managed.name = object.name AND managed.kind = object.kind)" ++
    "), mismatch AS ((SELECT * FROM expected EXCEPT ALL SELECT * FROM observed) UNION ALL " ++
    "(SELECT * FROM observed EXCEPT ALL SELECT * FROM expected)) " ++
    "SELECT CASE WHEN EXISTS (SELECT 1 FROM mismatch) " ++
    "THEN error('Unexpected Stage 1 catalog definition') ELSE true END;", []⟩

def catalog_statements (validated : ValidatedCatalog) : List SqlStatement :=
  let schemas := (stageOneStartupCatalog.map (·.owner.schema)).eraseDups
  let definitions := validated.catalog.definitions
  schemas.map (fun schema => ⟨"CREATE SCHEMA IF NOT EXISTS " ++ schema ++ ";", []⟩) ++
    definitions.map (fun entry => ⟨entry.statement, []⟩) ++ [compare_catalog definitions schemas]

def commit_catalog (database : ProjectDatabase) (commit : TransactionRequest → DatabaseReply CommitReceipt)
    (request : PrepareRequest) (validated : ValidatedCatalog) (trace : String) : PipelineReply InstalledSchema :=
  match catalog_statements validated with
  | [] => .failure (.internal_error .invalid_schema_bundle trace)
  | first :: rest =>
    let transaction_id := request.invocation_id ++ "/schema"
    let transaction : TransactionRequest := ⟨database.writer, transaction_id, first, rest⟩
    (submit_transaction commit database trace transaction_id transaction).and_then fun committed =>
      .ok ⟨request, validated.catalog.definitions.map (·.object), committed⟩

end Anechoic.SchemaInstallation
