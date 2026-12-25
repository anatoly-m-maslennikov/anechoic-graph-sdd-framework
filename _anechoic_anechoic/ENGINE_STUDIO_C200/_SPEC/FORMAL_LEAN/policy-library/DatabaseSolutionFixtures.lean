import DbServerSolution
import DbAdapterSolution

open FormalSpec Anechoic.LocalDatabase
open Anechoic.DbServer.Solution Anechoic.DbAdapter.Solution

namespace Anechoic.DatabaseSolutionFixture

def exchange : Exchange :=
  ⟨"db-server", "exchange-1", "trace-1", by decide, by decide, by decide⟩
def database : DatabasePath := ⟨"/fixture/alpha.duckdb"⟩
def reader : Connection .ro := ⟨database, exchange.server_instance, "reader"⟩
def writer : Connection .rw := ⟨database, exchange.server_instance, "writer"⟩
def read_request : ReadRequest := ⟨reader, ⟨"SELECT ?", [.null]⟩⟩
def write_request : TransactionRequest := ⟨writer, "tx-1", ⟨"INSERT INTO t VALUES (?)", [.null]⟩, []⟩
def rows : QueryRows := ⟨[⟨"value", "INTEGER"⟩], [[.null]]⟩
def commit : CommitReceipt := ⟨writer, "tx-1", "commit-1"⟩

def native : NativeOperations where
  accepting_requests := true
  create_exclusive := fun _ => .ok .created
  existing_file_identity := fun path => some ("fixture-file:" ++ path.path)
  connect_existing := fun mode path identity =>
    .ok ⟨if mode == .ro then "reader" else "writer", path.path, identity, true⟩
  read_one_in_read_only_transaction := fun _ => .ok rows
  write_transaction := fun request => .ok (.committed commit (List.replicate (request.rest.length + 1) none))

def connections : ConnectionRegistry :=
  let opened : Except (CallError Fault) ConnectionRegistry := do
    let (registry, _) ← open_in_requested_mode exchange native (.start exchange) .ro database
    let (registry, _) ← open_in_requested_mode exchange native registry .rw database
    pure registry
  opened.toOption.getD (.start exchange)

def returned (output : DatabaseReply Value) : CallObservation Value :=
  .reply_received exchange.server_instance ⟨exchange.invocation_id, output⟩

def server : ServerCalls where
  create_database := fun _ path => returned (reply (.ok ⟨path, exchange.server_instance⟩))
  open_database := fun mode _ path =>
    returned (reply ((open_in_requested_mode exchange native connections mode path).map Prod.snd))
  execute_query
    | .ro, _, request => returned (reply (read_from_open_connection exchange native connections request))
    | .rw, _, request => returned (reply (commit_ordered_transaction exchange native connections request))

#guard
  let second := { write_request with transaction_id := "next" }
  let unrelated := { second with connection := { second.connection with connection_id := "other" } }
  match reserve_native_write [] write_request with
  | none => false
  | some active =>
    let lost := settle_native_write active write_request (.missing_reply "trace")
    let foreign := settle_native_write active write_request (.aborted write_request.connection "foreign" "trace")
    let uncertain := { native with write_transaction := fun _ => .error (.refused_input "Rejected SQL" false) }
    let busy := fun held =>
      let (unchanged, response) := execute_owned_write exchange native connections held second
      unchanged == held && match response.result with
      | .error ⟨.internal_error (.write_connection_busy tx) trace, []⟩ =>
        tx == second.transaction_id && trace == exchange.trace_id
      | _ => false
    let (held, response) := execute_owned_write exchange uncertain connections [] write_request
    let done := settle_native_write active write_request
      (.aborted write_request.connection write_request.transaction_id "trace")
    response.is_unknown && busy held && busy active && busy lost && busy foreign &&
      (reserve_native_write active unrelated).isSome &&
      (execute_owned_write exchange native connections done write_request).2.result.isOk

#guard
  let active : List NativeWrite := [⟨writer, "prior-tx"⟩]
  let (held, result) := execute_owned_write exchange native connections active write_request
  let forwarded := correlated_reply exchange (.write write_request) (·.matches write_request) (returned result)
  held == active && !forwarded.is_unknown && match forwarded.result with
  | .error ⟨.internal_error (.write_connection_busy id) trace, []⟩ =>
    id == write_request.transaction_id && trace == exchange.trace_id
  | _ => false

end Anechoic.DatabaseSolutionFixture
