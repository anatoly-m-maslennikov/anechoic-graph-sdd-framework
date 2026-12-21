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
#guard
  let failed : DatabaseReply TransactionResult :=
    { result := .error ⟨.internal_error (.transaction_aborted "tx-1") "native-trace", []⟩
      warnings := [⟨"native warning", none⟩] }
  let observed := correlated_reply exchange (.write write_request)
    (·.matches write_request) (returned failed)
  match observed.result with
  | .error ⟨.internal_error (.transaction_aborted tx) trace, []⟩ =>
    tx == "tx-1" && trace == "native-trace" && observed.warnings.length == 1
  | _ => false

private def unknown_submitted_write (observed : DatabaseReply TransactionResult) : Bool :=
  match observed.result with
  | .error ⟨.internal_error (.database (.commit_outcome_unknown tx)) trace, []⟩ =>
    tx == write_request.transaction_id && trace == exchange.trace_id
  | _ => false

#guard [
    (.transaction_aborted "other", "native-trace"),
    (.database (.commit_outcome_unknown "other"), "native-trace"),
    (.database (.table_write_failed ⟨"test", "table"⟩ "other"), "native-trace"),
    (.transaction_aborted "tx-1", " "),
    (.server_unavailable, "native-trace")
  ].all fun (fault, trace) =>
    let failed := returned ({ result := .error ⟨.internal_error fault trace, []⟩ } : DatabaseReply TransactionResult)
    unknown_submitted_write (correlated_reply exchange (.write write_request) (·.matches write_request) failed)

#guard
  let errors : FormalSpec.Errors (FormalSpec.CallError Fault) :=
    ⟨.internal_error (.transaction_aborted "tx-1") "trace",
      [.internal_error (.database (.commit_outcome_unknown "other")) "trace"]⟩
  let observed := returned ({ result := .error errors } : DatabaseReply TransactionResult)
  unknown_submitted_write (correlated_reply exchange (.write write_request) (·.matches write_request) observed)

#guard [
    .reply_received "foreign" ⟨"exchange-1", reply (.ok ⟨commit, [none]⟩)⟩,
    .reply_received "db-server" ⟨"other-exchange", reply (.ok ⟨commit, [none]⟩)⟩,
    returned (reply (.ok ⟨commit, []⟩)),
    returned (reply (.ok ⟨commit, [some ⟨[], [[.null]]⟩]⟩)),
    returned (reply (fail exchange (.database (.commit_outcome_unknown "tx-1"))))
  ].all fun observed =>
    unknown_submitted_write (correlated_reply exchange (.write write_request) (·.matches write_request) observed)

#guard [
    .create_cleanup_failed ⟨⟨"/fixture/other.duckdb"⟩, exchange.server_instance⟩,
    .create_cleanup_failed ⟨database, "foreign"⟩,
    .create_failed ⟨"/fixture/other.duckdb"⟩
  ].all fun fault =>
    let receiver := { server with create_database := fun _ _ => returned (reply (fail exchange fault)) }
    match (provision_on_server exchange receiver database).result with
    | .error ⟨.internal_error (.create_outcome_unknown path) _, []⟩ => path == database
    | _ => false

#guard
  let owner := { native with create_exclusive := fun _ => .ok .created_cleanup_failed }
  let receiver := { server with
    create_database := fun sent path => returned (reply (create_at_unoccupied_path sent owner path)) }
  match (provision_on_server exchange receiver database).result with
  | .error ⟨.internal_error (.create_cleanup_failed created) trace, []⟩ =>
    created.matches database exchange.server_instance && trace == exchange.trace_id
  | _ => false

#guard
  let failure := NativeFailure.operation_failed (.create_cleanup_failed ⟨database, exchange.server_instance⟩)
  let owner := { native with create_exclusive := fun _ => .error failure }
  match create_at_unoccupied_path exchange owner database with
  | .error (.internal_error (.create_outcome_unknown path) _) => path == database
  | _ => false

#guard [
    .error (.operation_failed (.transaction_aborted "tx-1")),
    .error (.operation_failed (.database (.table_write_failed ⟨"test", "table"⟩ "tx-1"))),
    .ok (.aborted { writer with connection_id := "foreign" } "tx-1" "native-trace"),
    .ok (.aborted writer "other" "native-trace"),
    .ok (.aborted writer "tx-1" "")
  ].all fun native_result =>
    let owner := { native with write_transaction := fun _ => native_result }
    unknown_submitted_write (reply (commit_ordered_transaction exchange owner connections write_request))

#guard
  let aborted := TransactionObservation.aborted writer "tx-1" "native-trace" (some ⟨"test", "table"⟩)
  let owner := { native with write_transaction := fun _ => .ok aborted }
  let observed := returned (reply (commit_ordered_transaction exchange owner connections write_request))
  match (correlated_reply exchange (.write write_request) (·.matches write_request) observed).result with
  | .error ⟨.internal_error (.database (.table_write_failed table tx)) trace, []⟩ =>
    table == ⟨"test", "table"⟩ && tx == "tx-1" && trace == "native-trace"
  | _ => false

#guard
  let request := { write_request with transaction_id := " \t" }
  match (write_on_server exchange { server with execute_query := fun _ _ _ => .reply_unavailable } request).result with
  | .error ⟨.invalid_input _, []⟩ => true
  | _ => false
