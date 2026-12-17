import LocalDatabase

namespace Anechoic.LocalDatabase

open FormalSpec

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

def require_transaction (exchange : Exchange) (request : TransactionRequest) :
    Except (CallError Fault) Unit := do
  require_connection exchange request.connection
  if request.transaction_id == "" then reject "Expected a transaction ID" else pure ()

end Anechoic.LocalDatabase
