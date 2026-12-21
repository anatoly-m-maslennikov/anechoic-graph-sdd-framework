import DatabaseSolutionFixtures

open FormalSpec Anechoic.LocalDatabase Anechoic.DatabaseSolutionFixture
open Anechoic.DbServer.Solution

private def other_database : DatabasePath := ⟨"/fixture/beta.duckdb"⟩

private def restarted_server : Exchange :=
  ⟨"next-server", "next-exchange", "next-trace", by decide, by decide, by decide⟩

#guard
  let no_open := { native with connect_existing := fun _ _ _ => .error (.refused_input "Native open ran" true) }
  match open_in_requested_mode exchange no_open connections .ro database,
        open_in_requested_mode exchange no_open connections .rw database with
  | .ok (ro_state, ro), .ok (rw_state, rw) =>
    ro == reader && rw == writer && ro_state.entries.length == 2 && rw_state.entries.length == 2
  | _, _ => false

#guard
  let open_other := { native with connect_existing := fun _ path id => .ok ⟨"other-writer", path.path, id, true⟩ }
  match open_in_requested_mode exchange open_other connections .rw other_database with
  | .ok (updated, other) =>
    updated.issued_id .rw database == some writer.connection_id &&
      updated.issued_id .rw other_database == some other.connection_id &&
      updated.issued_id .ro other_database == none
  | _ => false

#guard ["", " ", reader.connection_id, writer.connection_id].all fun invalid_id =>
  let invalid_open := { native with connect_existing := fun _ path id => .ok ⟨invalid_id, path.path, id, true⟩ }
  match open_in_requested_mode exchange invalid_open connections .ro other_database with
  | .error (.internal_error (.open_failed path) trace) =>
    path == other_database && trace == exchange.trace_id
  | _ => false

#guard
  let open_plain := open_in_requested_mode exchange native
  match open_plain (.start exchange) .ro database, open_plain (.start exchange) .rw database with
  | .ok (read_registry, ro), .ok (write_registry, rw) =>
    ro == reader && rw == writer &&
      read_registry.issued_id .ro database == some reader.connection_id &&
      write_registry.issued_id .rw database == some writer.connection_id
  | _, _ => false

#guard
  match open_in_requested_mode exchange native (.start exchange) .rw database with
  | .ok (with_writer, _) =>
    let separate := { native with connect_existing := fun _ _ id => .ok ⟨"reader", "other-native", id, true⟩ }
    match open_in_requested_mode exchange separate with_writer .ro database,
          open_in_requested_mode exchange native with_writer .ro database with
    | .error (.internal_error (.open_failed path) _), .ok (registry, connection) =>
      path == database && connection == reader &&
        (registry.entries.map (·.native_database)).eraseDups == [database.path]
    | _, _ => false
  | .error _ => false

#guard
  let missing := { native with
    existing_file_identity := fun _ => none
    connect_existing := fun _ _ _ => .error (.refused_input "Native open ran" true) }
  match open_in_requested_mode exchange missing connections .rw database with
  | .error (.internal_error (.database_missing path) trace) =>
    path == database && trace == exchange.trace_id
  | _ => false

#guard
  let replaced := { native with
    existing_file_identity := fun _ => some "replacement"
    connect_existing := fun _ _ _ => .error (.refused_input "Native open ran" true) }
  match open_in_requested_mode exchange replaced connections .rw database with
  | .error (.internal_error (.open_failed path) _) => path == database
  | _ => false

#guard [(false, false), (false, true), (true, false)].all fun (no_create, same_identity) =>
  let invalid := { native with
    connect_existing := fun _ path id =>
      .ok ⟨"reader", path.path, if same_identity then id else "replacement", no_create⟩ }
  match open_in_requested_mode exchange invalid (.start exchange) .ro database with
  | .error (.internal_error (.open_failed path) _) => path == database
  | _ => false

private def refuses_handle (result : Except (CallError Fault) Value) : Bool :=
  match result with
  | .error (.invalid_input diagnostic) => diagnostic == "Expected a live connection for this server, path and mode"
  | _ => false

#guard [none, some "replacement"].all fun identity =>
  let changed := { native with existing_file_identity := fun _ => identity }
  refuses_handle (read_from_open_connection exchange changed connections read_request) &&
    refuses_handle (commit_ordered_transaction exchange changed connections write_request)

#guard
  let forged_reads : List (Connection .ro) := [
    { reader with connection_id := writer.connection_id },
    { reader with database := other_database },
    { reader with connection_id := "unissued" },
    { reader with server_instance := "foreign-server" }
  ]
  forged_reads.all fun connection =>
    refuses_handle (read_from_open_connection exchange native connections { read_request with connection })

#guard
  let forged_writes : List (Connection .rw) := [
    { writer with connection_id := reader.connection_id },
    { writer with database := other_database },
    { writer with connection_id := "unissued" }
  ]
  forged_writes.all fun connection =>
    refuses_handle (commit_ordered_transaction exchange native connections { write_request with connection })

#guard
  match open_in_requested_mode restarted_server native (.start restarted_server) .rw database with
  | .ok (updated, new_writer) =>
    new_writer.connection_id == writer.connection_id &&
      new_writer.server_instance == restarted_server.server_instance &&
      refuses_handle (commit_ordered_transaction restarted_server native updated write_request) &&
      refuses_handle (commit_ordered_transaction restarted_server native connections write_request)
  | _ => false
