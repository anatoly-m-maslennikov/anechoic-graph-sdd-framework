import FileAuthority
import FormalActivationInputs
import EndpointContracts

namespace Anechoic.LocalFiles

open FormalSpec FormalSpec.Api Anechoic.Programmatic

inductive FileFailure where
  | open_refused
  | read_failed (path : String)
  | invalid_readback
  | preflight_failed (diagnostic : String)
  | write_failed (diagnostic : String)
  | write_outcome_unknown

abbrev FileReply (Value : Type) := Observation Value (CallError FileFailure) Warning FileEffect

def FileReply.typed_errors (Value : Type) : TypedErrorOutput (FileReply Value) where
  Cause := Errors (CallError FileFailure) × List Warning × List FileEffect
  mapping := {
    encode := fun (errors, warnings, effects) =>
      ⟨.error errors, warnings, effects⟩
    decode := fun reply => match reply.result with
      | .ok _ => none
      | .error errors => some (errors, reply.warnings, reply.confirmed_effects)
    preserves_cause := fun (_, _, _) => rfl }
  witness := (⟨.invalid_input "Invalid file request", []⟩, [], [])

def FileReply.fail (error : CallError FileFailure) (confirmed : List FileEffect := []) : FileReply Value :=
  ⟨.error ⟨error, []⟩, [], confirmed⟩

def FileReply.ok (value : Value) (confirmed : List FileEffect := []) : FileReply Value :=
  ⟨.ok value, [], confirmed⟩

structure ProjectOpen where
  scope : RuntimeScope
  root : String
  deriving DecidableEq

inductive ReadOpen where
  | project (request : ProjectOpen)
  | startup (target : PathBinding)

-- Engine Runtime supplies the exact startup paths from installed settings and enabled Projects.
inductive ReadSession where
  | project (handle : FileHandle)
  | startup (target : PathBinding)

structure ReadRequest where
  session : ReadSession
  path : PathBinding

structure FileReadResult where
  path : PathBinding
  content : ByteArray
  digest : String

structure FindResult where
  directory : PathBinding
  paths : List PathBinding

structure MutationRequest where
  plan : FileMutation
  payload : Option ByteArray

structure ApplyRequest where
  handle : FileHandle
  mutations : List MutationRequest

def read_callers : CallerRule :=
  .only ((components.filter (permitsCaller · .fileRead)).map fun component => .component (displayName component))

def write_callers : CallerRule :=
  .only ((components.filter (permitsCaller · .fileEdit)).map fun component => .component (displayName component))

def read_access : Api.Access := {}
def write_access : Api.Access := { imports := [.file_adapter .rw] }

def endpoint (access : Api.Access) (caller : CallerRule) (name : String) (input output : Type)
    (effects : SideEffects access := .none) : ImportContract access where
  module_name := "C210"
  public_symbol := name
  caller := caller
  input := .call name input
  output := FileReply output
  typed_errors := FileReply.typed_errors output
  side_effects := effects

def open_read_contract : ImportContract read_access := endpoint read_access read_callers "open_file_read" ReadOpen ReadSession

def open_write_contract : ImportContract read_access :=
  endpoint read_access write_callers "open_file_write" ProjectOpen FileHandle

def read_contract : ImportContract read_access := endpoint read_access read_callers "read_file" ReadRequest FileReadResult

def find_contract : ImportContract read_access := endpoint read_access read_callers "find_files" ReadRequest FindResult

def apply_contract : ImportContract write_access :=
  endpoint write_access write_callers "apply_file_effects" ApplyRequest (List FileEditReceipt) (.from_access (.file .rw))

end Anechoic.LocalFiles
