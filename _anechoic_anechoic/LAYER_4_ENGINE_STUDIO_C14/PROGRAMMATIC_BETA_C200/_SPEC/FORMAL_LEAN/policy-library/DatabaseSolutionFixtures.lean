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
  open_existing := fun mode _ => .ok ⟨if mode == .ro then "reader" else "writer", true, true⟩
  read_one := fun _ => .ok rows
  write_transaction := fun _ => .ok (.committed commit)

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
    let cannot_release := (execute_owned_write exchange uncertain connections [] write_request).any fun (held, response) =>
      response.is_unknown && (execute_owned_write exchange native connections held second).isNone
    let done := settle_native_write active write_request
      (.aborted write_request.connection write_request.transaction_id "trace")
    cannot_release && (execute_owned_write exchange native connections active second).isNone &&
      (reserve_native_write active unrelated).isSome &&
      (execute_owned_write exchange native connections lost second).isNone &&
      (execute_owned_write exchange native connections foreign second).isNone &&
      (execute_owned_write exchange native connections done second).isSome

end Anechoic.DatabaseSolutionFixture
