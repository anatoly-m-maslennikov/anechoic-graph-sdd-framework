import DatabaseSolutionReadWriteChecks

open Anechoic.LocalDatabase Anechoic.DatabaseSolutionFixture
open Anechoic.DbServer.Solution Anechoic.DbAdapter.Solution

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
