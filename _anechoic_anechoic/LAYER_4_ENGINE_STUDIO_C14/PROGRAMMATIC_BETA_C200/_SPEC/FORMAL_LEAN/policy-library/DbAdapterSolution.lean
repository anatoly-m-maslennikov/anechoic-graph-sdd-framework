import DbAdapterContract
import DatabaseSolutionSteps

namespace Anechoic.DbAdapter.Solution

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase

inductive CallObservation (Value : Type) where
  | reply_received (server_instance : String) (reply : ReplyObservation (DatabaseReply Value))
  | not_dispatched
  | reply_unavailable

/- Each port makes one call to its corresponding C202 Endpoint in this exchange.
   A transport can report not_dispatched only with evidence that no request was sent. -/
structure ServerCalls where
  create_database : Exchange → DatabasePath → CallObservation CreatedDatabase
  open_database : (mode : AccessMode) → Exchange → DatabasePath → CallObservation (Connection mode)
  execute_query : (mode : AccessMode) → Exchange → (sql_signature mode).1 → CallObservation (sql_signature mode).2

def correlated_reply (exchange : Exchange) (operation : Operation)
    (valid_value : Value → Bool) : CallObservation Value → DatabaseReply Value
  | .not_dispatched => reply (fail exchange .server_unavailable)
  | .reply_unavailable => reply (fail exchange operation.unsettled)
  | .reply_received server observation =>
    if server != exchange.server_instance || !observation.matches exchange.invocation_id then
      reply (fail exchange operation.unsettled)
    else match observation.output.result with
      | .ok value =>
        if valid_value value then observation.output else reply (fail exchange operation.unsettled)
      | .error errors =>
        if errors.to_list.all (operation.matches_error server) then observation.output
        else reply (fail exchange operation.unsettled)

def provision_on_server (exchange : Exchange) (server : ServerCalls) (database : DatabasePath) :
    DatabaseReply CreatedDatabase :=
  match require_path database with
  | .error error => reply (.error error)
  | .ok () => correlated_reply exchange (.create database)
      (fun receipt => receipt.matches database exchange.server_instance) (server.create_database exchange database)

def open_on_server (exchange : Exchange) (server : ServerCalls) (mode : AccessMode) (database : DatabasePath) :
    DatabaseReply (Connection mode) :=
  match require_path database with
  | .error error => reply (.error error)
  | .ok () => correlated_reply exchange (.open_database database)
      (fun receipt => receipt.matches database exchange.server_instance) (server.open_database mode exchange database)

def read_on_server (exchange : Exchange) (server : ServerCalls) (request : ReadRequest) : DatabaseReply QueryRows :=
  match require_connection exchange request.connection with
  | .error error => reply (.error error)
  | .ok () => correlated_reply exchange (.read request.connection.database)
      QueryRows.aligned (server.execute_query .ro exchange request)

def write_on_server (exchange : Exchange) (server : ServerCalls) (request : TransactionRequest) :
    DatabaseReply CommitReceipt :=
  match require_transaction exchange request with
  | .error error => reply (.error error)
  | .ok () => correlated_reply exchange (.write request)
      (·.matches request) (server.execute_query .rw exchange request)

end Anechoic.DbAdapter.Solution
