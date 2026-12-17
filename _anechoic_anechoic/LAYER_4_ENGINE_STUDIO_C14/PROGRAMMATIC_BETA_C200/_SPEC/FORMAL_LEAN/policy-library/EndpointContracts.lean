import BehaviorTraits.typed_errors
import SchemaDefinition

namespace FormalSpec.Api

inductive ImportPermission where
  | db_adapter (mode : AccessMode)
  | file_adapter (mode : AccessMode)
  | module (name : String)
  deriving DecidableEq

structure DatabaseAccess where
  ro : List String := []
  rw : List String := []
  request_effects : List DatabaseRequestEffect := []
  definitions : List SchemaDefinition := []

structure EndpointRef where
  owner : String
  name : String
  deriving DecidableEq

structure Access where
  imports : List ImportPermission := []
  calls : List EndpointRef := []
  db : DatabaseAccess := {}

def Access.valid (access : Access) : Bool :=
  (access.db.ro.isEmpty || access.imports.contains (.db_adapter .ro)) &&
  ((access.db.rw.isEmpty && access.db.definitions.isEmpty) || access.imports.contains (.db_adapter .rw)) &&
  access.imports.all (fun permission => match permission with
    | .module name => name.toList.any (fun char => !char.isWhitespace)
    | _ => true)

def Access.database_reads (access : Access) : List FormalSpec.Access :=
  access.db.ro.map (fun table => .db table .ro)

structure Request where
  endpoint : String
  parameters : Type

def Request.call (endpoint : String) (parameters : Type := Unit) : Request :=
  ⟨endpoint, parameters⟩

inductive WriteMode where
  | rw

inductive EffectScope where
  | db (mode : WriteMode)
  | file (mode : WriteMode)

inductive DeclaredEffect where
  | write_db (table : String)
  | define_db (object : SchemaDefinition)
  | database_request (effect : DatabaseRequestEffect)
  | write_files
  deriving DecidableEq

inductive SideEffects (access : Access) where
  | none
  | from_access (scope : EffectScope)
  | database_request (effect : DatabaseRequestEffect)

def SideEffects.database_writes : SideEffects access → List FormalSpec.Access
  | .from_access (.db .rw) => access.db.rw.map (fun table => .db table .rw)
  | .none | .from_access (.file .rw) | .database_request _ => []

def SideEffects.declared : SideEffects access → List DeclaredEffect
  | .none => []
  | .from_access (.db .rw) => access.db.rw.map .write_db
  | .from_access (.file .rw) => [.write_files]
  | .database_request effect => [.database_request effect]

structure CallDeclaration where
  target : EndpointRef
  request : Type
  reply : Type
  mode : Option FormalSpec.AccessMode := none

structure ApcContract (access : Access) where
  input : Request
  output : Type
  typed_errors : TypedErrorOutput output
  side_effects : SideEffects access
  traits : List (Trait output) := []
  caller : CallerRule := .only []
  calls : List CallDeclaration := []
  delegated_effects : List DeclaredEffect := []
  schema_effects : List SchemaDefinition := []

def ApcContract.valid (contract : ApcContract access) : Bool :=
  access.valid && contract.input.endpoint.toList.any (fun char => !char.isWhitespace) &&
    contract.schema_effects.all access.db.definitions.contains &&
    (match contract.side_effects with
     | .none => true
     | .from_access (.db .rw) => !access.db.rw.isEmpty
     | .from_access (.file .rw) => access.imports.contains (.file_adapter .rw)
     | .database_request effect => access.db.request_effects.contains effect)

inductive IpcTransport where
  | unix_domain_socket
  | loopback_tcp
  deriving DecidableEq

structure IpcBinding where
  transport : IpcTransport
  address_setting : String
  message_protocol : String

inductive IpcCallScope where
  | process
  | project_runtime_instance
  deriving DecidableEq

structure IpcContract (access : Access) extends ApcContract access where
  binding : IpcBinding
  call_scope : IpcCallScope

def IpcContract.valid (contract : IpcContract access) : Bool :=
  contract.toApcContract.valid && !contract.binding.address_setting.trimAscii.isEmpty &&
    !contract.binding.message_protocol.trimAscii.isEmpty

structure ImportContract (access : Access) extends ApcContract access where
  module_name : String
  public_symbol : String

structure HttpContract (access : Access) extends ApcContract access where
  method : String
  path : String

structure SoapContract (access : Access) extends ApcContract access where
  service : String
  operation : String

end FormalSpec.Api
