import DbServerContract
import DatabaseSolutionSteps

namespace Anechoic.DbServer.Solution

open FormalSpec Anechoic.LocalDatabase

inductive NativeFailure where
  | refused_input (diagnostic : String)
  | operation_failed (fault : Fault)

inductive CreateObservation where
  | created
  | created_cleanup_failed

-- Report refused input only when the native outcome confirms no committed effect.
structure NativeOperations where
  accepting_requests : Bool
  create_exclusive : DatabasePath → Except NativeFailure CreateObservation
  open_existing : AccessMode → DatabasePath → Except NativeFailure String
  read_one : ReadRequest → Except NativeFailure QueryRows
  write_transaction : TransactionRequest → Except NativeFailure CommitReceipt

def report_native_failure (exchange : Exchange) : NativeFailure → Except (CallError Fault) Value
  | .refused_input diagnostic => reject diagnostic
  | .operation_failed fault => fail exchange fault

def observe_readiness (exchange : Exchange) (native : NativeOperations) : StartupHealth :=
  ⟨exchange.server_instance, native.accepting_requests⟩

def create_at_unoccupied_path (exchange : Exchange) (native : NativeOperations)
    (database : DatabasePath) : Except (CallError Fault) CreatedDatabase := do
  require_path database
  let created : CreatedDatabase := ⟨database, exchange.server_instance⟩
  match native.create_exclusive database with
  | .ok .created => pure created
  | .ok .created_cleanup_failed => fail exchange (.create_cleanup_failed created)
  | .error failure => report_native_failure exchange failure

def open_in_requested_mode (exchange : Exchange) (native : NativeOperations)
    (mode : AccessMode) (database : DatabasePath) : Except (CallError Fault) (Connection mode) := do
  require_path database
  match native.open_existing mode database with
  | .ok id =>
    let connection : Connection mode := ⟨database, exchange.server_instance, id⟩
    if connection.matches database exchange.server_instance then pure connection
    else fail exchange (.open_failed database)
  | .error failure => report_native_failure exchange failure

def read_from_open_connection (exchange : Exchange) (native : NativeOperations)
    (request : ReadRequest) : Except (CallError Fault) QueryRows := do
  require_connection exchange request.connection
  match native.read_one request with
  | .ok rows =>
    if rows.aligned then pure rows else fail exchange (.read_failed request.connection.database)
  | .error failure => report_native_failure exchange failure

def commit_ordered_transaction (exchange : Exchange) (native : NativeOperations)
    (request : TransactionRequest) : Except (CallError Fault) CommitReceipt := do
  require_transaction exchange request
  match native.write_transaction request with
  | .ok receipt =>
    if receipt.matches request then pure receipt
    else fail exchange (.database (.commit_outcome_unknown request.transaction_id))
  | .error failure => report_native_failure exchange failure

end Anechoic.DbServer.Solution
