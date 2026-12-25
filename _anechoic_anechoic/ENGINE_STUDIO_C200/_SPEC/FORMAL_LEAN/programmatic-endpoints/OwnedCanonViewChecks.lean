import OwnedSchemaSolution
import ForegroundPipelineFixtures

open Anechoic.Foreground Anechoic.SchemaInstallation Anechoic.SchemaInstallation.Owned
open Anechoic.Programmatic.Endpoint (DataObject)
open ForegroundPipelineFixtures

private def owner := "C215"
private def mode := CatalogMode.regularTablesAndViews
private def tables := requiredRegularCanonObjects owner
private def views := regularViews owner
private def view := views.headD ⟨.canon, "missing", true⟩
private def foreign : DataObject := ⟨.canon, "mrt_project", false⟩

private def create (object : DataObject) : String :=
  if object.isView then s!"CREATE VIEW {object.qualifiedName} AS SELECT 1;"
  else s!"CREATE TABLE {object.qualifiedName} (x INT);"

/-- The view comes first in this deliberately unordered trusted bundle, and an
    upstream table is present as an input dependency, not a C215 object. -/
private def installed : InstalledCatalog :=
  ⟨"stage-one", "view-image", (views ++ [foreign] ++ tables).map fun object => ⟨object, create object, create object⟩⟩

private def trusted : TrustedCaller :=
  ⟨owner, fixture_database.scope.project, fixture_database.writer.connection_id⟩

private def request (objects : List DataObject) : PrepareOwned :=
  ⟨⟨fixture_database.scope, "view-setup", installed.schema_version, installed.basis⟩,
   ⟨owner, trusted.projectId, ⟨trusted.issuedWriterId, owner, trusted.projectId⟩,
     objects.map fun object => ⟨object, owner⟩⟩⟩

#guard (objectsFor mode owner) == tables ++ views && views.length == 1
#guard (objectsFor mode "C213").isEmpty
#guard admitsFor mode trusted (request (tables ++ views)).ownership
#guard !(admitsFor mode trusted (request tables).ownership)
#guard !(admitsFor .regularTables trusted (request (tables ++ views)).ownership)
#guard !(admitsFor mode trusted (request (tables ++ views ++ [foreign])).ownership)
#guard !(admitsFor mode trusted (request (tables ++ [view, view])).ownership)

#guard match planFor mode installed owner with
  | .ok statements =>
    (statements.take 6).map (·.sql) == ["CREATE SCHEMA IF NOT EXISTS canon;"] ++ (tables ++ views).map create &&
    statements.length == 11 &&
    (statements.drop 6 |>.take 4).all (fun stmt => (stmt.sql.splitOn "FROM duckdb_tables()").length == 2) &&
    (statements.getLast?.any fun stmt => (stmt.sql.splitOn "FROM duckdb_views()").length == 2) &&
    statements.all (fun stmt => (stmt.sql.splitOn foreign.qualifiedName).length == 1)
  | _ => false

#guard (planFor mode { installed with definitions := installed.definitions.drop 1 } owner).isOk == false
#guard let reply := prepareFor mode fixture_database trusted installed commit_fixture "trace" (request (tables ++ views))
    reply.result.toOption.any fun receipt =>
      receipt.objects == tables ++ views && receipt.database_commit.transaction_id == "view-setup/schema" &&
        receipt.database_commit.connection == fixture_database.writer
