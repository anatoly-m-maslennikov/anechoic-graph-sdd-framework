import LocalDatabaseAccessChecks

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase
open Anechoic

private def connection : Connection .rw := ⟨⟨"/fixture/first.duckdb"⟩, "server", "connection"⟩
private def transaction : TransactionRequest := ⟨connection, "txn", ⟨"INSERT INTO t VALUES (?)", [.null]⟩, []⟩
private def receipt : CommitReceipt := ⟨connection, "txn", "commit"⟩

#guard (classify_transaction transaction (.committed receipt)).isSome
#guard (classify_transaction transaction (.committed { receipt with transaction_id := "wrong" })).isNone
#guard (classify_transaction transaction (.committed { receipt with
  connection := { connection with database := ⟨"/fixture/second.duckdb"⟩ } })).isNone
#guard (classify_transaction transaction (.committed { receipt with commit_id := "" })).isNone
#guard (classify_transaction transaction (.aborted connection "other" "trace")).isNone
#guard match classify_transaction transaction (.aborted connection "txn" "trace") with
  | some (.error (.internal_error (.transaction_aborted "txn") "trace")) => true
  | _ => false
#guard match classify_transaction transaction (.missing_reply "lost") with
  | some (.error error) => ({ result := .error ⟨error, []⟩ } : DatabaseReply CommitReceipt).is_unknown
  | _ => false

#guard (Connection.matches (mode := .ro) ⟨⟨"/fixture/second.duckdb"⟩, "server", "read"⟩
  ⟨"/fixture/second.duckdb"⟩ "server")
#guard !(connection.matches ⟨"/fixture/first.duckdb"⟩ "different-server")
#guard (CreatedDatabase.matches ⟨⟨"/fixture/second.duckdb"⟩, "server"⟩
  ⟨"/fixture/second.duckdb"⟩ "server") &&
  !(CreatedDatabase.matches ⟨⟨"/fixture/second.duckdb"⟩, "server"⟩
    ⟨"/fixture/first.duckdb"⟩ "server")
#guard !({ columns := [], rows := [[Lean.Json.null]] } : QueryRows).aligned
