open FormalSpec Anechoic.Foreground Anechoic.SchemaInstallation
open Anechoic.LocalDatabase (Connection TransactionRequest CommitReceipt DatabaseReply)
open Anechoic.Programmatic.Endpoint (dataCatalog stageOneStartupCatalog)

private def fixture_database : ProjectDatabase :=
  ⟨⟨"project", "runtime", "instance"⟩, ⟨⟨"/project/atoms.duckdb"⟩, "db-server", "writer"⟩⟩

private def fixture_request : PrepareRequest :=
  ⟨fixture_database.scope, "prepare", fixture_catalog.schema_version, fixture_catalog.basis⟩

private def exact_stage_one_transaction (request : TransactionRequest) : Bool :=
  let statements := request.first :: request.rest
  (statements.take 18).map (·.sql) == [
    "CREATE SCHEMA IF NOT EXISTS anechoic_loader;", "CREATE SCHEMA IF NOT EXISTS atom_processor;",
    "CREATE SCHEMA IF NOT EXISTS canon;"] ++ fixture_catalog.definitions.map (·.statement) &&
  statements.length == 19 && (statements.getLast?).any (·.sql.startsWith "WITH expected") &&
  statements.all (·.parameters.isEmpty)

private def fixture_commit (request : TransactionRequest) : DatabaseReply CommitReceipt :=
  ⟨.done, .ok ⟨request.connection, request.transaction_id,
    if exact_stage_one_transaction request then "committed" else ""⟩, []⟩

#guard
  let outcome := _root_.prepare_schema fixture_database fixture_catalog fixture_commit "trace" fixture_request
  match outcome.result with
  | .error _ => false
  | .ok ready =>
    ready.objects == stageOneStartupCatalog &&
    ready.database_commit.connection == fixture_database.writer &&
    ready.database_commit.transaction_id == "prepare/schema" &&
    outcome.confirmed_effects.length == 1 &&
    Anechoic.SchemaInstallation.access.db.rw.isEmpty

#guard
  let incomplete := { fixture_catalog with definitions := fixture_catalog.definitions.drop 1 }
  let duplicate := { fixture_catalog with
    definitions := fixture_catalog.definitions.take 1 ++ fixture_catalog.definitions }
  let later := { fixture_catalog with definitions := dataCatalog.map fun object => ⟨object, "fixture DDL", "native definition"⟩ }
  let unordered := { fixture_catalog with definitions := fixture_catalog.definitions.reverse }
  [incomplete, duplicate, later, unordered].all fun catalog =>
    let outcome := _root_.prepare_schema fixture_database catalog fixture_commit "trace" fixture_request
    match outcome.result with
    | .error ⟨.internal_error .invalid_schema_bundle "trace", []⟩ => outcome.confirmed_effects.isEmpty
    | _ => false

#guard
  let outcome := _root_.prepare_schema fixture_database fixture_catalog fixture_commit "trace"
    { fixture_request with catalog_basis := "foreign-basis" }
  match outcome.result with
  | .error ⟨.invalid_input _, []⟩ => outcome.confirmed_effects.isEmpty
  | _ => false

#guard
  let writer := fun (request : TransactionRequest) =>
    fixture_commit { request with transaction_id := "foreign-installation" }
  let outcome := _root_.prepare_schema fixture_database fixture_catalog writer "trace" fixture_request
  outcome.is_unknown && outcome.confirmed_effects.isEmpty
