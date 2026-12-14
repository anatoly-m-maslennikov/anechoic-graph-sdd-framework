import FormalSpecBackend

namespace FormalSpec.Api

inductive ImportPermission where
  | db_adapter (mode : AccessMode)
  | file_adapter (mode : AccessMode)
  | module (name : String)
  deriving DecidableEq

structure DatabaseAccess where
  ro : List String := []
  rw : List String := []

structure Access where
  imports : List ImportPermission := []
  calls : List String := []
  db : DatabaseAccess := {}

def Access.valid (access : Access) : Bool :=
  (access.db.ro.isEmpty || access.imports.contains (.db_adapter .ro)) &&
  (access.db.rw.isEmpty || access.imports.contains (.db_adapter .rw))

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

inductive SideEffects (access : Access) where
  | none
  | from_access (scope : EffectScope)

def SideEffects.database_writes : SideEffects access → List FormalSpec.Access
  | .from_access (.db .rw) => access.db.rw.map (fun table => .db table .rw)
  | .none | .from_access (.file .rw) => []

def SideEffects.admits_db_receipts (effects : SideEffects access)
    (receipts : List EffectReceipt) : Bool :=
  (receipts.map (·.target)).eraseDups.length == receipts.length &&
  receipts.all fun observed =>
    !observed.receipt.trimAscii.isEmpty && effects.database_writes.contains (.db observed.target .rw)

structure ApcContract (access : Access) where
  input : Request
  output : Type
  side_effects : SideEffects access
  traits : List (Trait output) := []
  caller : CallerRule := .only []
  admit_reply : SideEffects access → output → Bool := fun _ _ => true

def ApcContract.accepts_reply (contract : ApcContract access) : contract.output → Bool :=
  contract.admit_reply contract.side_effects

def ApcContract.valid (contract : ApcContract access) : Bool :=
  access.valid && !contract.input.endpoint.isEmpty &&
    (match contract.side_effects with
     | .none => true
     | .from_access (.db .rw) => !access.db.rw.isEmpty
     | .from_access (.file .rw) => access.imports.contains (.file_adapter .rw))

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
