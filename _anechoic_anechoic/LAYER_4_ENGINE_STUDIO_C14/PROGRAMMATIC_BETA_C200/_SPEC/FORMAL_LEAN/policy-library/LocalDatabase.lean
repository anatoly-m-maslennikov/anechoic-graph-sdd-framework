import Lean.Data.Json.Basic
import DatabaseFailure
import EndpointContracts
import BehaviorTraits.reply_correlation

namespace Anechoic.LocalDatabase

open FormalSpec FormalSpec.Api Anechoic.Programmatic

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

inductive Fault where
  | server_unavailable
  | database_missing (database : DatabasePath)
  | database_already_exists (database : DatabasePath)
  | create_failed (database : DatabasePath)
  | create_cleanup_failed (created : CreatedDatabase)
  | create_outcome_unknown (database : DatabasePath)
  | open_failed (database : DatabasePath)
  | read_failed (database : DatabasePath)
  | write_connection_busy (transaction_id : String)
  | transaction_aborted (transaction_id : String)
  | database (failure : DatabaseFailure)

structure DatabaseReply (Value : Type) where
  status : Completion := .done
  result : Except (Errors (CallError Fault)) Value
  warnings : List Warning := []

/-- Internal receipt-only consumers may discard rows after the endpoint reply
    has been checked; the C209 forwarding path must keep them. -/
def DatabaseReply.receipt_only (reply : DatabaseReply TransactionResult) : DatabaseReply CommitReceipt :=
  { status := reply.status, result := reply.result.map (·.receipt), warnings := reply.warnings }

def DatabaseReply.typed_errors (Value : Type) : Api.TypedErrorOutput (DatabaseReply Value) where
  Cause := Errors (CallError Fault) × List Warning
  mapping := {
    encode := fun (errors, warnings) => { result := .error errors, warnings }
    decode := fun reply => match reply.result with
      | .ok _ => none
      | .error errors => some (errors, reply.warnings)
    preserves_cause := fun (_, _) => rfl }
  witness := (⟨.invalid_input "Invalid database request", []⟩, [])

def DatabaseReply.is_unknown (reply : DatabaseReply Value) : Bool :=
  match reply.result with
  | .ok _ => false
  | .error errors => errors.to_list.any fun
    | .internal_error (.create_outcome_unknown _) _ => true
    | .internal_error (.database (.commit_outcome_unknown _)) _ => true
    | _ => false

inductive TransactionObservation where
  | committed (receipt : CommitReceipt) (results : List (Option QueryRows) := [])
  | aborted (connection : Connection .rw) (transaction_id trace : String)
      (table : Option TableName := none)
  | missing_reply (trace : String)

def classify_transaction (request : TransactionRequest) (observed : TransactionObservation) :
    Option (Except (CallError Fault) CommitReceipt) :=
  if request.transaction_id.trimAscii.isEmpty then none
  else match observed with
  | .committed receipt _ => if receipt.matches request then some (.ok receipt) else none
  | .aborted connection transaction_id trace table =>
    if connection == request.connection && transaction_id == request.transaction_id && !trace.trimAscii.isEmpty then
      let fault := match table with
        | some name => if name.valid then Fault.database (.table_write_failed name transaction_id)
            else .transaction_aborted transaction_id
        | none => .transaction_aborted transaction_id
      some (.error (.internal_error fault trace))
    else none
  | .missing_reply trace =>
    if trace.trimAscii.isEmpty then none
    else some (.error (.internal_error (.database (.commit_outcome_unknown request.transaction_id)) trace))

/-- Require a complete result for caller success. Native settlement is classified
    separately so an invalid result list cannot keep a confirmed commit reserved. -/
def classify_transaction_result (request : TransactionRequest) (observed : TransactionObservation) :
    Option (Except (CallError Fault) TransactionResult) := do
  match ← classify_transaction request observed with
  | .error error => pure (.error error)
  | .ok receipt =>
    match observed with
    | .committed _ rows =>
      let result : TransactionResult := ⟨receipt, rows⟩
      if result.matches request then some (.ok result) else none
    | _ => none

structure LocalBinding where
  ipc : IpcBinding
  unix_socket : ipc.transport = .unix_domain_socket

def ipc_endpoint (access : Api.Access) (binding : LocalBinding) (caller : CallerRule)
    (name : String) (input output : Type) (effects : SideEffects access := .none) : IpcContract access where
  binding := binding.ipc
  call_scope := .process
  caller := caller
  input := .call name input
  output := DatabaseReply output
  typed_errors := DatabaseReply.typed_errors output
  side_effects := effects
  traits := [.reply_correlation]

def import_endpoint (access : Api.Access) (caller : CallerRule) (module_name name : String)
    (request reply : Type) (target : IpcContract server_access) (mode : Option AccessMode := none) :
    ImportContract access where
  caller := caller
  module_name := module_name
  public_symbol := name
  input := .call name request
  output := DatabaseReply reply
  typed_errors := DatabaseReply.typed_errors reply
  side_effects := .none
  traits := [.reply_correlation]
  calls := [⟨⟨"C202", target.input.endpoint⟩, target.input.parameters, target.output, mode⟩]
  delegated_effects := target.side_effects.declared

end Anechoic.LocalDatabase
