import EndpointContracts

namespace FormalSpec.Api

structure ContractEntry where
  owner : String
  access : Access
  contract : ApcContract access
  mode : Option FormalSpec.AccessMode := none

def ContractEntry.ref (entry : ContractEntry) : EndpointRef :=
  ⟨entry.owner, entry.contract.input.endpoint⟩

def ContractEntry.route (entry : ContractEntry) : EndpointRef × Option FormalSpec.AccessMode :=
  (entry.ref, entry.mode)

def resolve_contract (catalog : List ContractEntry) (target : EndpointRef)
    (mode : Option FormalSpec.AccessMode := none) : Option ContractEntry :=
  match catalog.filter (fun entry => entry.route == (target, mode)) with
  | [entry] => some entry
  | _ => none

def call_admitted (source destination : ContractEntry) (principal : Caller)
    (call : CallDeclaration) : Bool :=
  source.contract.valid && destination.contract.valid &&
  destination.route == (call.target, call.mode) &&
  source.access.calls.contains call.target &&
  destination.contract.caller.permits principal &&
  (destination.contract.side_effects.declared ++ destination.contract.schema_effects.map DeclaredEffect.define_db ++
    destination.contract.delegated_effects).all
    source.contract.delegated_effects.contains

/-- The principal comes from the caller's Component Identity in Project Structure. -/
def call_compatible (catalog : List ContractEntry) (principal_of : String → Option Caller)
    (source : ContractEntry) (call : CallDeclaration) : Prop :=
  match resolve_contract catalog call.target call.mode, principal_of source.owner with
  | some destination, some (.component name) =>
    call_admitted source destination (.component name) call = true ∧
    call.request = destination.contract.input.parameters ∧ call.reply = destination.contract.output
  | _, _ => False

def peer_calls_compatible (catalog : List ContractEntry) (principal_of : String → Option Caller) : Prop :=
  (catalog.map ContractEntry.route).Nodup ∧
  ∀ source ∈ catalog, source.contract.valid = true ∧
    ∀ call ∈ source.contract.calls, call_compatible catalog principal_of source call

structure ImportExport where
  owner : String
  permission : ImportPermission
  callers : CallerRule

def import_admitted (exports : List ImportExport) (principal : Caller)
    (permission : ImportPermission) : Bool :=
  match exports.filter (fun entry => entry.permission == permission), principal with
  | [entry], .component _ => entry.owner.toList.any (fun char => !char.isWhitespace) &&
      entry.callers.permits principal
  | _, _ => false

def peer_imports_compatible (exports : List ImportExport) (principal : Caller) (access : Access) : Bool :=
  access.valid && access.imports.all (import_admitted exports principal)

end FormalSpec.Api
