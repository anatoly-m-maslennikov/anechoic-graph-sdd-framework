import EndpointContracts

namespace FormalSpec.Api

def Access.within (child ceiling : Access) : Bool :=
  child.imports.all ceiling.imports.contains &&
  child.calls.all ceiling.calls.contains &&
  child.db.ro.all ceiling.db.ro.contains &&
  child.db.rw.all ceiling.db.rw.contains

structure ChildAccessLimit where
  parent : String
  child : String
  ceiling : Access

def ChildAccessLimit.admits (limit : ChildAccessLimit)
    (parent_of : String → Option String) (child : String) (access : Access) : Bool :=
  limit.child == child && parent_of child == some limit.parent &&
  access.valid && limit.ceiling.valid && access.within limit.ceiling

structure ContractEntry where
  owner : String
  access : Access
  contract : ApcContract access

def ContractEntry.ref (entry : ContractEntry) : EndpointRef :=
  ⟨entry.owner, entry.contract.input.endpoint⟩

def resolve_contract (catalog : List ContractEntry) (target : EndpointRef) : Option ContractEntry :=
  match catalog.filter (fun entry => entry.ref == target) with
  | [entry] => some entry
  | _ => none

def call_admitted (source destination : ContractEntry) (principal : Caller)
    (call : CallDeclaration) : Bool :=
  source.contract.valid && destination.contract.valid &&
  source.access.calls.contains call.target &&
  destination.contract.caller.permits principal &&
  (destination.contract.side_effects.declared ++ destination.contract.delegated_effects).all
    source.contract.delegated_effects.contains

/-- The principal comes from the caller's Component Identity in Project Structure. -/
def call_compatible (catalog : List ContractEntry) (principal_of : String → Option Caller)
    (source : ContractEntry) (call : CallDeclaration) : Prop :=
  match resolve_contract catalog call.target, principal_of source.owner with
  | some destination, some (.component name) =>
    call_admitted source destination (.component name) call = true ∧
    call.request = destination.contract.input.parameters ∧ call.reply = destination.contract.output
  | _, _ => False

def contracts_compatible (catalog : List ContractEntry) (principal_of : String → Option Caller) : Prop :=
  (catalog.map ContractEntry.ref).Nodup ∧
  ∀ source ∈ catalog, source.contract.valid = true ∧
    ∀ call ∈ source.contract.calls, call_compatible catalog principal_of source call

end FormalSpec.Api
