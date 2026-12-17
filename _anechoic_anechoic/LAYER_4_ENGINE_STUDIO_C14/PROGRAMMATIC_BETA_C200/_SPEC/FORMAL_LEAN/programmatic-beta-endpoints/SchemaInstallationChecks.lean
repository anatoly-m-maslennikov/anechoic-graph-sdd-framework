open FormalSpec Anechoic.Foreground Anechoic.SchemaInstallation
open Anechoic.LocalDatabase (Connection TransactionRequest CommitReceipt DatabaseReply)
open Anechoic.Programmatic.Endpoint (dataCatalog)

private def fixture_database : ProjectDatabase :=
  ⟨⟨"project", "runtime", "instance"⟩, ⟨⟨"/project/atoms.duckdb"⟩, "db-server", "writer"⟩⟩

private def fixture_catalog : InstalledCatalog :=
  ⟨"version", "installed-basis", dataCatalog.map fun object => ⟨object, "fixture DDL"⟩⟩

private def fixture_request : PrepareRequest :=
  ⟨fixture_database.scope, "prepare", fixture_catalog.schema_version, fixture_catalog.basis⟩

private def fixture_write : WritePort InstalledCatalog where
  prepare := fun connection transaction catalog =>
    ⟨connection, transaction, ⟨catalog.basis, []⟩, []⟩
  commit := fun request =>
    ⟨.done, .ok ⟨request.connection, request.transaction_id, "committed"⟩, []⟩

#guard
  let outcome := _root_.prepare_schema fixture_database fixture_catalog fixture_write "trace" fixture_request
  match outcome.result with
  | .error _ => false
  | .ok ready =>
    ready.objects == dataCatalog &&
    ready.database_commit.connection == fixture_database.writer &&
    ready.database_commit.transaction_id == "prepare/schema" &&
    outcome.confirmed_effects.length == 1 &&
    Anechoic.SchemaInstallation.access.db.rw.isEmpty

#guard
  let incomplete := { fixture_catalog with definitions := fixture_catalog.definitions.drop 1 }
  let duplicate := { fixture_catalog with
    definitions := fixture_catalog.definitions.take 1 ++ fixture_catalog.definitions }
  [incomplete, duplicate].all fun catalog =>
    let outcome := _root_.prepare_schema fixture_database catalog fixture_write "trace" fixture_request
    match outcome.result with
    | .error ⟨.internal_error .invalid_schema_bundle "trace", []⟩ => outcome.confirmed_effects.isEmpty
    | _ => false

#guard
  let outcome := _root_.prepare_schema fixture_database fixture_catalog fixture_write "trace"
    { fixture_request with catalog_basis := "foreign-basis" }
  match outcome.result with
  | .error ⟨.invalid_input _, []⟩ => outcome.confirmed_effects.isEmpty
  | _ => false

#guard
  let writer := { fixture_write with
    commit := fun request => fixture_write.commit { request with transaction_id := "foreign-installation" } }
  let outcome := _root_.prepare_schema fixture_database fixture_catalog writer "trace" fixture_request
  outcome.is_unknown && outcome.confirmed_effects.isEmpty
