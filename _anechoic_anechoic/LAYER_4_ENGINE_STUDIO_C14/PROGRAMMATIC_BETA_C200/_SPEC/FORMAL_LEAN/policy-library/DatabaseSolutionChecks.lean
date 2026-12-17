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
  | .ok receipt => receipt.matches write_request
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
#guard match read_from_open_connection exchange { native with read_one := fun _ => .ok ⟨[], [[.null]]⟩ } read_request with
  | .error (.internal_error (.read_failed _) trace) => trace == exchange.trace_id
  | _ => false
#guard match commit_ordered_transaction exchange
    { native with write_transaction := fun _ => .ok { commit with transaction_id := "other" } } write_request with
  | .error (.internal_error (.database (.commit_outcome_unknown tx)) trace) =>
    tx == write_request.transaction_id && trace == exchange.trace_id
  | _ => false
#guard match commit_ordered_transaction exchange
    { native with write_transaction := fun _ => .error (.refused_input "Invalid SQL") } write_request with
  | .error (.invalid_input diagnostic) => diagnostic == "Invalid SQL"
  | _ => false

#guard match (provision_on_server exchange
    { server with create_database := fun _ _ => .reply_unavailable } database).result with
  | .error ⟨.internal_error (.create_outcome_unknown path) trace, []⟩ =>
    path == database && trace == exchange.trace_id
  | _ => false
#guard match (write_on_server exchange
    { server with execute_query := fun _ _ _ => .reply_unavailable } write_request).result with
  | .error ⟨.internal_error (.database (.commit_outcome_unknown tx)) trace, []⟩ =>
    tx == write_request.transaction_id && trace == exchange.trace_id
  | _ => false
#guard match (write_on_server exchange
    { server with execute_query := fun _ _ _ => .not_dispatched } write_request).result with
  | .error ⟨.internal_error .server_unavailable _, []⟩ => true
  | _ => false
#guard (correlated_reply exchange (.database (.commit_outcome_unknown "tx-1"))
  (·.matches write_request) (.reply_received "foreign" ⟨"exchange-1", reply (.ok commit)⟩)).is_unknown
#guard (correlated_reply exchange (.database (.commit_outcome_unknown "tx-1"))
  (·.matches write_request) (.reply_received "db-server" ⟨"other-exchange", reply (.ok commit)⟩)).is_unknown
#guard
  let failed : DatabaseReply CommitReceipt :=
    { result := .error ⟨.internal_error (.transaction_aborted "tx-1") "native-trace", []⟩
      warnings := [⟨"native warning", none⟩] }
  let observed := correlated_reply exchange (.database (.commit_outcome_unknown "tx-1"))
    (·.matches write_request) (returned failed)
  match observed.result with
  | .error ⟨.internal_error (.transaction_aborted tx) trace, []⟩ =>
    tx == "tx-1" && trace == "native-trace" && observed.warnings.length == 1
  | _ => false
