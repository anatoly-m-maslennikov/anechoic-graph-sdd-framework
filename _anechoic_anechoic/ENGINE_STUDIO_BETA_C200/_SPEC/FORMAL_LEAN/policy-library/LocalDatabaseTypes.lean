import Lean.Data.Json.Basic
import EndpointContracts

namespace Anechoic.LocalDatabase

open FormalSpec FormalSpec.Api

structure DatabasePath where
  path : String
  deriving DecidableEq

def DatabasePath.valid (database : DatabasePath) : Bool :=
  database.path.startsWith "/" && database.path != "/" &&
    database.path.toList.all (fun char => char.toNat != 0)

structure StartupHealth where
  server_instance : String
  ready : Bool

structure CreatedDatabase where
  database : DatabasePath
  server_instance : String

def CreatedDatabase.matches (receipt : CreatedDatabase) (database : DatabasePath) (instance_id : String) : Bool :=
  database.valid && receipt.database == database && instance_id != "" &&
    receipt.server_instance == instance_id

structure Connection (mode : AccessMode) where
  database : DatabasePath
  server_instance : String
  connection_id : String
  deriving DecidableEq

def Connection.matches (connection : Connection mode) (database : DatabasePath) (instance_id : String) : Bool :=
  database.valid && connection.database == database && instance_id != "" &&
    connection.server_instance == instance_id && connection.connection_id != ""

structure SqlStatement where
  sql : String
  parameters : List Lean.Json := []

structure ReadRequest where
  connection : Connection .ro
  statement : SqlStatement

structure TransactionRequest where
  connection : Connection .rw
  transaction_id : String
  first : SqlStatement
  rest : List SqlStatement := []

structure Column where
  name : String
  sql_type : String

structure QueryRows where
  columns : List Column
  rows : List (List Lean.Json)

def QueryRows.aligned (result : QueryRows) : Bool :=
  result.rows.all (fun row => row.length == result.columns.length)

structure CommitReceipt where
  connection : Connection .rw
  transaction_id : String
  commit_id : String

def CommitReceipt.matches (receipt : CommitReceipt) (request : TransactionRequest) : Bool :=
  !request.transaction_id.trimAscii.isEmpty && receipt.transaction_id == request.transaction_id &&
    receipt.connection == request.connection && receipt.commit_id != ""

/-- One position per input statement. `none` means it did not return rows;
    a row-producing statement with zero rows still has a result with columns. -/
structure TransactionResult where
  receipt : CommitReceipt
  results : List (Option QueryRows)

def TransactionResult.matches (result : TransactionResult) (request : TransactionRequest) : Bool :=
  result.receipt.matches request && result.results.length == request.rest.length + 1 &&
    result.results.all (fun rows => rows.all QueryRows.aligned)

def sql_signature : AccessMode → Type × Type
  | .ro => (ReadRequest, QueryRows)
  | .rw => (TransactionRequest, TransactionResult)

end Anechoic.LocalDatabase
