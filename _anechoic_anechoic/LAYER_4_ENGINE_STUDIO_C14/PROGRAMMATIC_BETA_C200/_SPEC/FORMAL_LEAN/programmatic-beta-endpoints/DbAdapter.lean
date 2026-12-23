import DbServer
import RoutePolicy

namespace Anechoic.Programmatic.Endpoint

def dbCallers (access : Access) : List Principal :=
  (components.filter (fun component => permitsCaller component access)).map Principal.component

def open_read : Contract :=
  contract .dbAdapter "open_read" .adaptDatabase .library (dbCallers .dbRead)
    { required := dbCallFields ++ [("credential_ref", .text)] }
    (.record [("invocation_id", .text), ("handle", .text), ("mode", .literal "RO"),
      ("original_component", .text)] [])
    [success, { failure [.missing, .io] with database_failures := [.database_unavailable] }]

def open_write : Contract :=
  contract .dbAdapter "open_write" .adaptDatabase .library (dbCallers .dbWrite)
    { required := dbCallFields ++ [("credential_ref", .text)] }
    (.record [("invocation_id", .text), ("handle", .text), ("mode", .literal "RW"),
      ("original_component", .text)] [])
    [success, { failure [.missing, .io] with database_failures := [.database_unavailable] }]

def read_sql : Contract :=
  contract .dbAdapter "read_sql" .adaptDatabase .library (dbCallers .dbRead)
    { required := dbCallFields ++ [("handle", .text), ("statement", sqlStatement)] }
    queryReplyShape
    [success, { failure [.sql, .io] with database_failures :=
      [.database_unavailable, .table_read_failed, .unexpected_table_structure] }]

def write_sql : Contract :=
  contract .dbAdapter "write_sql" .adaptDatabase .library (dbCallers .dbWrite)
    { required := dbCallFields ++ [("handle", .text), ("transaction_id", .text),
        ("statements", .nonemptyArray sqlStatement)] }
    transactionReplyShape
    [success [.database], { failure [.sql, .io] with database_failures :=
      [.database_unavailable, .unexpected_table_structure, .table_write_failed] },
      { kind := .unknown, database_failures := [.commit_outcome_unknown] }]

def provision_database : Contract :=
  contract .dbAdapter "provision_database" .adaptDatabase .library (dbCallers .dbProvision)
    { required := dbCallFields ++ [("credential_ref", .text)] } create_database.output
    [success [.database], { failure [.io, .conflict] with database_failures := [.database_unavailable] }, uncertainty]

def dbAdapterEndpoints : List Contract := [open_read, open_write, read_sql, write_sql, provision_database]

def dbRoutes : DatabaseOperation → Contract × Contract
  | .provision => (provision_database, create_database)
  | .openConnection .ro => (open_read, open_database)
  | .openConnection .rw => (open_write, open_database)
  | .query .. => (read_sql, execute_query)
  | .transaction .. => (write_sql, execute_query)

/-- A Runtime-owned configuration for an atomic Stage 1 batch. It is resolved
    with the authenticated admission, rather than supplied in the SQL request. -/
structure InternalBatchCapability where
  owner : Component
  scope : AccessScope
  database : DatabaseTarget
  operation : String
  deriving DecidableEq, Repr

structure DatabaseAdmission where
  call : DatabaseCall
  observedScope : Scope
  originalCaller : Component
  serverCaller : Principal
  adapterGrant : EndpointGrant
  serverGrant : EndpointGrant
  databaseGrant : DatabaseGrant
  internalBatch : Option InternalBatchCapability

/-- Authentication binds both endpoint grants and the database grant to the
    original caller and the Runtime scope at both hops. -/
private def admitsDbRoute (admission : DatabaseAdmission) : Bool :=
  let scope := admission.call.request.scope
  let observed := admission.observedScope
  let (adapter, server) := dbRoutes admission.call.operation
  observed == ⟨scope.project, scope.runtime, scope.instanceId⟩ &&
    scope.caller == admission.originalCaller &&
    admits adapter admission.adapterGrant observed (.component admission.originalCaller)
      .dbAdapter adapter.name &&
    admits server admission.serverGrant observed admission.serverCaller .dbServer server.name &&
    admitsDatabase admission.databaseGrant admission.call

def admitsDbProvision (admission : DatabaseAdmission) : Bool :=
  admission.call.operation == .provision && admitsDbRoute admission

def admitsDbOpen (admission : DatabaseAdmission) : Bool :=
  match admission.call.operation with
  | .openConnection _ => admitsDbRoute admission
  | _ => false

def admitsDbOpening (admission : DatabaseAdmission) (opening : DatabaseOpening) : Bool :=
  admitsDbOpen admission && verifiesOpening admission.call opening

/-- The finite set of Runtime-owned Stage 1 operations permitted to issue an
    atomic internal batch. A write grant alone never selects this path. -/
def namedInternalBatch (owner : Component) (operation : String) : Bool :=
  match owner with
  | .engineRuntime => ["start_project", "dispatch_processor"].contains operation
  | .anechoicLoader => ["load_anechoic", "prepare_schema"].contains operation
  | .processors => ["prepare_schema", "materialize_current_hashes", "cleanup_staging",
      "apply_retention"].contains operation
  | .atomProjection => ["publish_atoms_and_relations", "prepare_schema"].contains operation
  | .projectModel => ["build_model", "bootstrap_model", "prepare_schema"].contains operation
  | .projectStructure => ["compileStructure", "prepare_schema"].contains operation
  | .architecture => ["publishToBeGraph", "prepare_schema"].contains operation
  | _ => false

/-- The capability is issued outside the caller-controlled SQL payload and is
    pinned to this owner, full operation scope, and database. -/
def admitsInternalBatch (admission : DatabaseAdmission) : Bool :=
  admission.internalBatch.any fun capability =>
    capability.owner == admission.originalCaller &&
      capability.scope == admission.call.request.scope &&
      capability.database == admission.call.database &&
      capability.operation == admission.call.request.scope.operation &&
      namedInternalBatch capability.owner capability.operation

/-- Pure arity part of the C202/C209 write rule. The Boolean must come
    from the authenticated internal batch grant, not the SQL body. -/
def writeStatementCountAllowed (statementCount : Nat) (internalBatchGranted : Bool) : Bool :=
  statementCount != 0 && (statementCount == 1 || internalBatchGranted)

def admitsSqlInventory (admission : DatabaseAdmission) : Bool :=
  match admission.call.operation with
  | .query _ statement => !statement.text.trimAscii.isEmpty
  | .transaction _ transactionId statements =>
    !transactionId.trimAscii.isEmpty &&
      statements.all (fun statement => !statement.text.trimAscii.isEmpty) &&
      writeStatementCountAllowed statements.length (admitsInternalBatch admission)
  | _ => false

/-- Bind execution to the authenticated native opening. SQL text is deliberately
    opaque here: DuckDB validates syntax and statement semantics. In particular,
    generic endpoint admission does not use object inventories, footprints, or
    role catalogs. -/
def matchesOpenedConnection (call : DatabaseCall) (connection : ConnectionBinding) : Bool :=
  bindsConnection connection call &&
    match call.operation with
    | .query handle _ => connection.mode == .ro && handle == connection.handle
    | .transaction handle _ _ => connection.mode == .rw && handle == connection.handle
    | _ => false

def admitsDbSql (admission openingAdmission : DatabaseAdmission)
    (opening : DatabaseOpening) : Bool :=
  admitsSqlInventory admission && admitsDbRoute admission && admitsDbOpening openingAdmission opening &&
    matchesOpenedConnection admission.call opening.connection

def dispatchDbLifecycle (admission : DatabaseAdmission) (attempt : DbAttempt) : Option DbAttempt :=
  if admitsDbProvision admission || admitsDbOpen admission then
    dispatchDbAttempt admission.call attempt
  else none

def dispatchDbSql (admission openingAdmission : DatabaseAdmission)
    (opening : DatabaseOpening) (attempt : DbAttempt) : Option DbAttempt :=
  if admitsDbSql admission openingAdmission opening then
    dispatchDbAttempt admission.call attempt
  else none

end Anechoic.Programmatic.Endpoint
