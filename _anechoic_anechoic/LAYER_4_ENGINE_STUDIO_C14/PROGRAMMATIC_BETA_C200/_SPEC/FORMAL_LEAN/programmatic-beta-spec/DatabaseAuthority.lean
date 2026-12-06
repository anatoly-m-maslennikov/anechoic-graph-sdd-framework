import project.anechoic_boundaries

namespace Anechoic.Programmatic

structure DatabaseTarget where
  name : String
  storageId : String
  deriving DecidableEq, Repr

/-- The parameter pin binds the ordered DB values and their types, including null. -/
structure SqlCommand where
  text : String
  parameterPin : String
  deriving DecidableEq, Repr

inductive DatabaseOperation where
  | provision
  | openConnection (mode : Mode)
  | query (handle : String) (statement : SqlCommand)
  | transaction (handle transactionId : String) (statements : List SqlCommand)
  deriving DecidableEq, Repr

def DatabaseOperation.access : DatabaseOperation → Access
  | .provision => .dbProvision
  | .openConnection .ro | .query .. => .dbRead
  | .openConnection .rw | .transaction .. => .dbWrite

structure DatabaseCall where
  invocationId : String
  database : DatabaseTarget
  request : AccessRequest
  operation : DatabaseOperation
  deriving DecidableEq, Repr

/-- This grant comes from the admitted Project and serving Runtime binding.
    The object identifiers denote effective DB objects, including dependencies. -/
structure DatabaseGrant where
  authority : Grant
  database : DatabaseTarget
  readable : List String
  writable : List String
  deriving DecidableEq, Repr

def admitsDatabase (grant : DatabaseGrant) (call : DatabaseCall) : Bool :=
  let scope := call.request.scope
  [call.invocationId, call.database.name, call.database.storageId, scope.project, scope.runtime,
   scope.instanceId, scope.target, scope.operation].all (fun value => !value.isEmpty) &&
    call.database == grant.database && call.request.action == call.operation.access &&
    admits grant.authority call.request

structure ConnectionBinding where
  handle : String
  database : DatabaseTarget
  project : String
  runtime : String
  instanceId : String
  caller : Component
  mode : Mode
  deriving DecidableEq, Repr

def bindsConnection (connection : ConnectionBinding) (call : DatabaseCall) : Bool :=
  let scope := call.request.scope
  !connection.handle.isEmpty && connection.database == call.database &&
    connection.project == scope.project && connection.runtime == scope.runtime &&
    connection.instanceId == scope.instanceId && connection.caller == scope.caller

/-- Authentication supplies the actual engine opening receipt and the invocation it answers. -/
structure DatabaseOpening where
  invocation : DatabaseCall
  connection : ConnectionBinding
  deriving DecidableEq, Repr

def verifiesOpening (call : DatabaseCall) (observed : DatabaseOpening) : Bool :=
  match call.operation with
  | .openConnection mode =>
    observed.invocation == call && bindsConnection observed.connection call &&
      observed.connection.mode == mode
  | _ => false

inductive SqlKind where
  | readOnly | write | schemaDefinition | rowDelete
  | transactionControl | externalIo | unclassified
  deriving DecidableEq, Repr

structure SqlFootprint where
  kind : SqlKind
  reads : List String
  writes : List String
  deriving DecidableEq, Repr

/-- The executing engine supplies one footprint per submitted statement, in order.
    Inspection covers effective dependencies and effects on the same execution basis.
    Opaque statements or effects are unclassified. Caller assertions cannot supply this evidence. -/
structure SqlInspection where
  invocation : DatabaseCall
  connection : ConnectionBinding
  footprints : List SqlFootprint
  deriving DecidableEq, Repr

def coveredObjects (granted observed : List String) : Bool :=
  observed.all (fun object => !object.isEmpty && granted.contains object)

def permitsFootprint (access : Access) (grant : DatabaseGrant) (footprint : SqlFootprint) : Bool :=
  coveredObjects grant.readable footprint.reads && coveredObjects grant.writable footprint.writes &&
    match footprint.kind with
    | .readOnly => (access == .dbRead || access == .dbWrite) && footprint.writes.isEmpty
    | .write | .schemaDefinition | .rowDelete =>
        access == .dbWrite && !footprint.writes.isEmpty
    | _ => false

def validSqlCommand (statement : SqlCommand) : Bool :=
  !statement.text.isEmpty && !statement.parameterPin.isEmpty

def matchesInspection (grant : DatabaseGrant) (call : DatabaseCall)
    (connection : ConnectionBinding) (observed : SqlInspection) : Bool :=
  observed.invocation == call && observed.connection == connection &&
    bindsConnection connection call && permitsMode connection.mode call.operation.access &&
    match call.operation with
    | .query handle statement =>
      handle == connection.handle && validSqlCommand statement && observed.footprints.length == 1 &&
        observed.footprints.all (permitsFootprint .dbRead grant)
    | .transaction handle transactionId statements =>
      handle == connection.handle && !transactionId.isEmpty && !statements.isEmpty &&
        statements.all validSqlCommand && observed.footprints.length == statements.length &&
        observed.footprints.all (permitsFootprint .dbWrite grant)
    | _ => false

theorem provisioningDoesNotAuthorizeSql (grant : Grant) (call : DatabaseCall)
    (provisioning : grant.action = .dbProvision)
    (approved : admitsDatabase { authority := grant, database := call.database, readable := [], writable := [] }
      call = true) : call.operation = .provision := by
  unfold admitsDatabase at approved
  simp only [Bool.and_eq_true, beq_iff_eq] at approved
  have action := approved.1.2
  have authority := approved.2
  unfold admits at authority
  simp only [Bool.and_eq_true, beq_iff_eq] at authority
  rw [authority.1.1.1.2, provisioning] at action
  cases operation : call.operation with
  | provision => rfl
  | openConnection mode => cases mode <;> simp [operation, DatabaseOperation.access] at action
  | query => simp [operation, DatabaseOperation.access] at action
  | transaction => simp [operation, DatabaseOperation.access] at action

end Anechoic.Programmatic
