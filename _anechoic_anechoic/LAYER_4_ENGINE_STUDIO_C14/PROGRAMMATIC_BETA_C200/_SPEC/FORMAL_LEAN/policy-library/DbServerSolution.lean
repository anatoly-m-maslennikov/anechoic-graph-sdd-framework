import DbServerContract
import DatabaseSolutionSteps

namespace Anechoic.DbServer.Solution

open FormalSpec Anechoic.LocalDatabase

structure RegisteredConnection where
  database : DatabasePath
  mode : AccessMode
  id : String
  native_database : String
  file_identity : String

structure ConnectionRegistry where
  private mk ::
  server_instance : String
  entries : List RegisteredConnection

def ConnectionRegistry.start (exchange : Exchange) : ConnectionRegistry :=
  ⟨exchange.server_instance, []⟩

def ConnectionRegistry.issued_id (registry : ConnectionRegistry) (mode : AccessMode)
    (database : DatabasePath) : Option String :=
  (registry.entries.find? fun entry => entry.database == database && entry.mode == mode).map (·.id)

inductive NativeFailure where
  | refused_input (diagnostic : String) (confirmed_no_effects : Bool)
  | operation_failed (fault : Fault)

inductive CreateObservation where
  | created
  | created_cleanup_failed

-- Refusal and a definite create failure require evidence that no creation or write committed.
structure NativeConnectionOpen where
  id : String
  native_database : String
  file_identity : String
  no_create : Bool

structure NativeOperations where
  accepting_requests : Bool
  create_exclusive : DatabasePath → Except NativeFailure CreateObservation
  existing_file_identity : DatabasePath → Option String
  -- Open without creation, tied to the supplied existing-file identity.
  -- Both logical modes connect to the same native database and configuration.
  connect_existing : AccessMode → DatabasePath → String → Except NativeFailure NativeConnectionOpen
  -- DuckDB runs one bound statement in an engine-enforced read-only transaction.
  -- Settle the transaction before returning the rows or an error.
  read_one_in_read_only_transaction : ReadRequest → Except NativeFailure QueryRows
  -- Run as the trusted local DuckDB administrator on the issued RW connection.
  -- Collect one result per statement before commit; deliver only after commit.
  write_transaction : TransactionRequest → Except NativeFailure TransactionObservation

private def require_issued_connection (exchange : Exchange) (native : NativeOperations)
    (registry : ConnectionRegistry) (connection : Connection mode) : Except (CallError Fault) Unit :=
  if registry.server_instance == exchange.server_instance &&
      connection.server_instance == registry.server_instance &&
      registry.entries.any (fun entry => entry.database == connection.database &&
        entry.mode == mode && entry.id == connection.connection_id &&
        native.existing_file_identity connection.database == some entry.file_identity) then pure ()
  else reject "Expected a live connection for this server, path and mode"

private def report_native_failure (exchange : Exchange) (operation : Operation) :
    NativeFailure → Except (CallError Fault) Value
  | .refused_input diagnostic confirmed_no_effects =>
    if confirmed_no_effects && !diagnostic.trimAscii.isEmpty then reject diagnostic else fail exchange operation.unsettled
  | .operation_failed (.create_cleanup_failed _)
  | .operation_failed (.write_connection_busy _)
  | .operation_failed (.transaction_aborted _)
  | .operation_failed (.database (.table_write_failed ..)) =>
    fail exchange operation.unsettled
  | .operation_failed fault =>
    if operation.matches_fault exchange.server_instance fault then fail exchange fault
    else fail exchange operation.unsettled

def observe_readiness (exchange : Exchange) (native : NativeOperations) : StartupHealth :=
  ⟨exchange.server_instance, native.accepting_requests⟩

def create_at_unoccupied_path (exchange : Exchange) (native : NativeOperations)
    (database : DatabasePath) : Except (CallError Fault) CreatedDatabase := do
  require_path database
  let created : CreatedDatabase := ⟨database, exchange.server_instance⟩
  match native.create_exclusive database with
  | .ok .created => pure created
  | .ok .created_cleanup_failed => fail exchange (.create_cleanup_failed created)
  | .error failure => report_native_failure exchange (.create database) failure

def open_in_requested_mode (exchange : Exchange) (native : NativeOperations)
    (registry : ConnectionRegistry) (mode : AccessMode) (database : DatabasePath) :
    Except (CallError Fault) (ConnectionRegistry × Connection mode) := do
  require_path database
  if registry.server_instance != exchange.server_instance then
    return ← fail exchange (.open_failed database)
  let some identity := native.existing_file_identity database
    | return ← fail exchange (.database_missing database)
  if identity.trimAscii.isEmpty || registry.entries.any (fun entry =>
      (entry.database == database && entry.file_identity != identity) ||
      (entry.database != database && entry.file_identity == identity)) then
    return ← fail exchange (.open_failed database)
  if let some id := registry.issued_id mode database then
    return (registry, ⟨database, registry.server_instance, id⟩)
  match native.connect_existing mode database identity with
  | .ok opened =>
    let id := opened.id
    if !opened.no_create || opened.file_identity != identity ||
        id.trimAscii.isEmpty || opened.native_database.trimAscii.isEmpty ||
        registry.entries.any (fun entry => entry.id == id ||
          ((entry.database == database) != (entry.native_database == opened.native_database))) then
      fail exchange (.open_failed database)
    else
      let updated := { registry with entries := ⟨database, mode, id, opened.native_database, identity⟩ :: registry.entries }
      pure (updated, ⟨database, registry.server_instance, id⟩)
  | .error failure => report_native_failure exchange (.open_database database) failure

def read_from_open_connection (exchange : Exchange) (native : NativeOperations)
    (registry : ConnectionRegistry) (request : ReadRequest) : Except (CallError Fault) QueryRows := do
  require_issued_connection exchange native registry request.connection
  match native.read_one_in_read_only_transaction request with
  | .ok rows =>
    if rows.aligned then pure rows else fail exchange (.read_failed request.connection.database)
  | .error failure => report_native_failure exchange (.read request.connection.database) failure

structure NativeWrite where
  connection : Connection .rw
  transaction_id : String
  deriving DecidableEq

private def native_write_id (request : TransactionRequest) : NativeWrite :=
  ⟨request.connection, request.transaction_id⟩

def reserve_native_write (active : List NativeWrite) (request : TransactionRequest) :
    Option (List NativeWrite) :=
  if active.any (fun write => write.connection == request.connection) then none
  else some (native_write_id request :: active)

def settle_native_write (active : List NativeWrite) (request : TransactionRequest)
    (observed : TransactionObservation) : List NativeWrite :=
  if Api.owner_can_release (observed.settlement request) then
    active.filter (· != native_write_id request)
  else active

def execute_owned_write (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (active : List NativeWrite) (request : TransactionRequest) :
    List NativeWrite × DatabaseReply TransactionResult :=
  let admission : Except (CallError Fault) Unit := do
    require_issued_connection exchange native registry request.connection
    require_transaction_id request.transaction_id
  match admission with
  | .error error => (active, reply (.error error))
  | .ok () => Id.run do
    let some reserved := reserve_native_write active request
      | return (active, reply (fail exchange (.write_connection_busy request.transaction_id)))
    let operation := Operation.write request
    match native.write_transaction request with
    | .ok observed =>
      let settled := settle_native_write reserved request observed
      let result := (classify_transaction_result request observed).getD (fail exchange operation.unsettled)
      return (settled, reply result)
    | .error failure =>
      let settled := match failure with
        | .refused_input diagnostic confirmed_no_effects =>
          if confirmed_no_effects && !diagnostic.trimAscii.isEmpty then active else reserved
        | .operation_failed _ => reserved
      return (settled, reply (report_native_failure exchange operation failure))

def commit_ordered_transaction (exchange : Exchange) (native : NativeOperations)
    (registry : ConnectionRegistry) (request : TransactionRequest) : Except (CallError Fault) TransactionResult :=
  (execute_owned_write exchange native registry [] request).2.result.mapError (·.first)

end Anechoic.DbServer.Solution
