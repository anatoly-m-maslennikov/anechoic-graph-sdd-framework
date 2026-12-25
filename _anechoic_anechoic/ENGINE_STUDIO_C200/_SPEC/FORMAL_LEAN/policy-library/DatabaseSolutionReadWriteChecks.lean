import DatabaseSolutionFixtures

open Anechoic.LocalDatabase Anechoic.DatabaseSolutionFixture
open Anechoic.DbServer.Solution Anechoic.DbAdapter.Solution

#guard (observe_readiness exchange native).ready
#guard match (provision_on_server exchange server database).result with
  | .ok receipt => receipt.matches database exchange.server_instance
  | .error _ => false
#guard match (open_on_server exchange server .ro database).result with
  | .ok connection => connection == reader
  | .error _ => false
#guard match (open_on_server exchange server .rw database).result with
  | .ok connection => connection == writer
  | .error _ => false
#guard match (read_on_server exchange server read_request).result with
  | .ok result => result.aligned && result.rows.length == 1
  | .error _ => false
#guard match (write_on_server exchange server write_request).result with
  | .ok result => result.matches write_request && result.results.length == 1
  | .error _ => false

#guard
  let request := { write_request with rest := [⟨"SELECT ?", [.null]⟩, ⟨"SELECT 1 WHERE false", []⟩] }
  let empty_rows := { rows with rows := [] }
  let collected := [none, some rows, some empty_rows]
  let owner := { native with write_transaction := fun _ => .ok (.committed commit collected) }
  let receiver := { server with
    execute_query := fun
      | .ro, _, _ => .reply_unavailable
      | .rw, _, request => returned (reply (commit_ordered_transaction exchange owner connections request)) }
  match (write_on_server exchange receiver request).result with
  | .ok result =>
    match result.results with
    | [none, some first, some second] =>
      result.matches request && first.rows.length == 1 && second.rows.isEmpty && !second.columns.isEmpty
    | _ => false
  | .error _ => false

#guard match create_at_unoccupied_path exchange native ⟨"relative"⟩ with
  | .error (.invalid_input _) => true
  | _ => false
#guard
  let failed := reply (create_at_unoccupied_path exchange
    { native with create_exclusive := fun _ => .ok .created_cleanup_failed } database)
  match failed.result with
  | .error ⟨.internal_error (.create_cleanup_failed created) trace, []⟩ =>
    created.matches database exchange.server_instance && trace == exchange.trace_id && !failed.is_unknown
  | _ => false
#guard match read_from_open_connection exchange
    { native with read_one_in_read_only_transaction := fun _ => .ok ⟨[], [[.null]]⟩ } connections read_request with
  | .error (.internal_error (.read_failed _) trace) => trace == exchange.trace_id
  | _ => false
#guard match commit_ordered_transaction exchange
    { native with write_transaction := fun _ => .ok (.committed { commit with transaction_id := "other" }) }
    connections write_request with
  | .error (.internal_error (.database (.commit_outcome_unknown tx)) trace) =>
    tx == write_request.transaction_id && trace == exchange.trace_id
  | _ => false
#guard
  let owner := { native with write_transaction := fun _ => .ok (.committed commit []) }
  let (active, response) := execute_owned_write exchange owner connections [] write_request
  active.isEmpty && !response.result.isOk

#guard match commit_ordered_transaction exchange
    { native with write_transaction := fun _ => .error (.refused_input "Invalid SQL" true) } connections write_request with
  | .error (.invalid_input diagnostic) => diagnostic == "Invalid SQL"
  | _ => false
