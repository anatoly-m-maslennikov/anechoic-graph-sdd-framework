import LocalDatabase
import BehaviorTraits.retain_ownership_until_matching_settlement

namespace Anechoic.LocalDatabase

open FormalSpec

inductive Operation where
  | create (database : DatabasePath)
  | open_database (database : DatabasePath)
  | read (database : DatabasePath)
  | write (request : TransactionRequest)

def Operation.unsettled : Operation → Fault
  | .create database => .create_outcome_unknown database
  | .open_database database => .open_failed database
  | .read database => .read_failed database
  | .write request => .database (.commit_outcome_unknown request.transaction_id)

def Operation.matches_fault (server_instance : String) : Operation → Fault → Bool
  | .create database, .create_cleanup_failed created => created.matches database server_instance
  | .create expected, .database_already_exists path
  | .create expected, .create_failed path
  | .create expected, .create_outcome_unknown path
  | .open_database expected, .database_missing path
  | .open_database expected, .open_failed path
  | .read expected, .database_missing path
  | .read expected, .read_failed path => path == expected
  | .read _, .database (failure@(.table_read_failed _))
  | .read _, .database (failure@(.unexpected_table_structure ..)) => failure.valid
  | .write request, .write_connection_busy transaction_id
  | .write request, .transaction_aborted transaction_id =>
    !transaction_id.trimAscii.isEmpty && transaction_id == request.transaction_id
  | .write request, .database (failure@(.table_write_failed _ transaction_id))
  | .write request, .database (failure@(.commit_outcome_unknown transaction_id)) =>
    failure.valid && transaction_id == request.transaction_id
  | _, _ => false

def Operation.matches_error (operation : Operation) (server_instance : String) : CallError Fault → Bool
  | .invalid_input diagnostic => !diagnostic.trimAscii.isEmpty
  | .internal_error fault trace => !trace.trimAscii.isEmpty && operation.matches_fault server_instance fault

structure Exchange where
  server_instance : String
  invocation_id : String
  trace_id : String
  has_server_instance : server_instance ≠ ""
  has_invocation_id : invocation_id ≠ ""
  has_trace_id : trace_id ≠ ""

def reply (result : Except (CallError Fault) Value) : DatabaseReply Value :=
  { result := result.mapError fun error => ⟨error, []⟩ }

def reject (message : String) : Except (CallError Fault) Value :=
  .error (.invalid_input message)

def fail (exchange : Exchange) (fault : Fault) : Except (CallError Fault) Value :=
  .error (.internal_error fault exchange.trace_id)

def require_path (database : DatabasePath) : Except (CallError Fault) Unit :=
  if database.valid then .ok () else reject "Expected an absolute database path"

def require_connection (exchange : Exchange) (connection : Connection mode) :
    Except (CallError Fault) Unit :=
  if connection.matches connection.database exchange.server_instance then .ok ()
  else reject "Connection does not match the database server"

def require_transaction_id (transaction_id : String) : Except (CallError Fault) Unit :=
  if transaction_id.trimAscii.isEmpty then reject "Expected a transaction ID" else pure ()

def require_transaction (exchange : Exchange) (request : TransactionRequest) :
    Except (CallError Fault) Unit := do
  require_connection exchange request.connection
  require_transaction_id request.transaction_id

def TransactionObservation.settlement (observed : TransactionObservation)
    (request : TransactionRequest) : Option Api.Settlement :=
  (classify_transaction request observed).map fun result =>
    match observed, result with
    | .missing_reply _, _ => .unknown
    | _, .ok _ => .succeeded
    | _, .error _ => .failed

end Anechoic.LocalDatabase
