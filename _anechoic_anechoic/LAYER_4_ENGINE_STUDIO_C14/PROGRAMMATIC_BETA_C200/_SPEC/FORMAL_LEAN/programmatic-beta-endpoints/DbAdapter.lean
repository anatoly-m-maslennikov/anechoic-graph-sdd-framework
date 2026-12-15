import DbServer
import DataRoles
import RoutePolicy

namespace Anechoic.Programmatic.Endpoint

def dbCallers (access : Access) : List Principal :=
  (components.filter (fun component => permitsCaller component access)).map Principal.component

def open_read : Contract :=
  contract .dbAdapter "open_read" .adaptDatabase .library (dbCallers .dbRead)
    { required := dbCallFields ++ [("credential_ref", .text)] }
    (.record [("invocation_id", .text), ("handle", .text), ("mode", .literal "RO")] [])
    [success, { failure [.missing, .io] with database_failures := [.database_unavailable] }]

def open_write : Contract :=
  contract .dbAdapter "open_write" .adaptDatabase .library (dbCallers .dbWrite)
    { required := dbCallFields ++ [("credential_ref", .text)] }
    (.record [("invocation_id", .text), ("handle", .text), ("mode", .literal "RW")] [])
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
        ("statements", .array sqlStatement)] }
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

structure DatabaseAdmission where
  call : DatabaseCall
  observedScope : Scope
  originalCaller : Component
  serverCaller : Principal
  adapterGrant : EndpointGrant
  serverGrant : EndpointGrant
  databaseGrant : DatabaseGrant
  roleAuthority : Option (DataRoleCatalog × DatabaseRoleIssuance)

/-- Authentication binds the endpoint grants and the DB grant to both hops.
    For SQL it also resolves the active role catalog and grant issuance. -/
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

def admitsDbSql (admission openingAdmission : DatabaseAdmission)
    (opening : DatabaseOpening) (inspection : SqlInspection) : Bool :=
  admitsDbRoute admission && admitsDbOpening openingAdmission opening &&
    admission.roleAuthority.any (fun (catalog, issued) =>
      verifiesRoleIssuance catalog admission.databaseGrant issued &&
        fitsRoleInspection issued.action inspection) &&
    matchesInspection admission.databaseGrant admission.call opening.connection inspection

def dispatchDbLifecycle (admission : DatabaseAdmission) (attempt : DbAttempt) : Option DbAttempt :=
  if admitsDbProvision admission || admitsDbOpen admission then
    dispatchDbAttempt admission.call attempt
  else none

def dispatchDbSql (admission openingAdmission : DatabaseAdmission)
    (opening : DatabaseOpening) (inspection : SqlInspection) (attempt : DbAttempt) :
    Option DbAttempt :=
  if admitsDbSql admission openingAdmission opening inspection then
    dispatchDbAttempt admission.call attempt
  else none

end Anechoic.Programmatic.Endpoint
