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
  open_existing := fun mode _ => .ok (if mode == .ro then "reader" else "writer")
  read_one := fun _ => .ok rows
  write_transaction := fun _ => .ok (.committed commit)

def returned (output : DatabaseReply Value) : CallObservation Value :=
  .reply_received exchange.server_instance ⟨exchange.invocation_id, output⟩

def server : ServerCalls where
  create_database := fun _ path => returned (reply (.ok ⟨path, exchange.server_instance⟩))
  open_database := fun mode _ path => returned (reply (open_in_requested_mode exchange native mode path))
  execute_query
    | .ro, _, request => returned (reply (read_from_open_connection exchange native request))
    | .rw, _, request => returned (reply (commit_ordered_transaction exchange native request))

end Anechoic.DatabaseSolutionFixture
