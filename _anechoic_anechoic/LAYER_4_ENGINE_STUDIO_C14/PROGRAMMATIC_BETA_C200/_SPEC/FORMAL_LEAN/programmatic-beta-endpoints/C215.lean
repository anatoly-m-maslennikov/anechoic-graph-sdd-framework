import C214
import ParentChildContracts
import PeerContracts
import EntryManifest
import PipelineDataFlow

namespace FormalSpecBuilder

open FormalSpec.Api Anechoic.Programmatic.Endpoint

structure Basis where
  published_model : String
  published_structure : String
  declaration_snapshot : String

open CanonBuilder

structure ReviewedContract where
  contract : ContractEntry
  formal_contract : String
  formal_solution : Option String := none
  flow : Option EndpointFlow := none
  formal_access : Option String := none

structure PublishedSpec where
  source : String
  owner : String
  name : String
  formal_contract : String
  formal_solution : Option String
  calls : List (EndpointRef × Option FormalSpec.AccessMode)
  formal_access : Option String

structure CallSignature (call : CallDeclaration) (target : ContractEntry) : Type where
  request : call.request = target.contract.input.parameters
  reply : call.reply = target.contract.output

structure TraitDeclaration where
  name : String
  callers : CallerRule

structure SolutionReview where
  endpoint : EndpointRef
  contract_source : String
  solution_source : String
  calls : List (EndpointRef × Option FormalSpec.AccessMode)
  effects : List DeclaredEffect
  traits : List String := []
  access_source : Option String := none

structure SpecInput where
  structure_pin : String
  structure_rows : StructureBuilder.Candidate
  limits : List ChildAccessLimit
  exports : List ImportExport
  check_signature : (call : CallDeclaration) → (target : ContractEntry) → Option (CallSignature call target)
  traits : List TraitDeclaration := []
  solutions : List SolutionReview := []

private def verify_identity (structure_rows : StructureBuilder.Candidate)
    (entry : Declaration ReviewedContract) (spec : ReviewedContract) :
    Except String StructureBuilder.Identity := do
  let some (_, endpoint) := structure_rows.identities.rows.find? (·.1 == entry.id)
    | throw "No published Endpoint for this Spec"
  unless endpoint.kind == .endpoint && endpoint.name? == some spec.contract.ref.name &&
      endpoint.parent == some spec.contract.ref.owner &&
      endpoint.flow? == spec.flow.map StructureBuilder.flow_tag &&
      (structure_rows.sources.find? (·.1 == entry.id)).map Prod.snd == some entry.source do
    throw "Contract does not match the published Endpoint"
  return endpoint

private def admits_trait (catalog : List TraitDeclaration) (principal : Caller) (name : String) : Bool :=
  match catalog.filter (·.name == name) with
  | [entry] => !name.trimAscii.isEmpty && entry.callers.permits principal
  | _ => false

private def check_solution (input : SpecInput) (principal : Caller) (spec : ReviewedContract) :
    Except String Unit := do
  let some code := spec.formal_solution | return ()
  let ref := spec.contract.ref
  let [review] := input.solutions.filter (·.endpoint == ref)
    | throw "Expected one checked Solution for the Endpoint"
  unless review.access_source == spec.formal_access &&
      review.contract_source == spec.formal_contract && review.solution_source == code do
    throw "Checked Solution does not match the submitted Access, Contract, and Solution"
  let contract := spec.contract.contract
  unless review.calls.all (fun route => contract.calls.any (fun call => (call.target, call.mode) == route)) do
    throw "Solution calls an Endpoint not declared by its Contract"
  let effects := contract.side_effects.declared ++ contract.delegated_effects ++
    contract.schema_effects.map DeclaredEffect.define_db
  unless review.effects.all effects.contains do throw "Solution declares an effect outside its Contract"
  unless review.traits.all (admits_trait input.traits principal) do throw "Unadmitted Solution Behavior Trait"

private def admit_spec (input : SpecInput) (catalog : List (Declaration ReviewedContract))
    (entry : Declaration ReviewedContract) (spec : ReviewedContract) : Except String (PublishedSpec × List String) := do
  let _ ← verify_identity input.structure_rows entry spec
  let rows := input.structure_rows.identities.rows
  let parent_of := fun id => (rows.find? (·.1 == id)).bind (·.2.parent)
  let some (_, owner) := rows.find? (·.1 == spec.contract.owner)
    | throw "No published Component owns this Endpoint"
  let some principal := owner.name? | throw "Published owner has no name"
  unless spec.contract.contract.valid && !spec.formal_contract.trimAscii.isEmpty &&
      spec.formal_access.all (fun code => !code.trimAscii.isEmpty) &&
      spec.formal_solution.all (fun code => !code.trimAscii.isEmpty) do throw "Invalid Contract or Solution"
  unless spec.contract.contract.traits.all (fun trait => admits_trait input.traits (.component principal) trait.name) do
    throw "Unadmitted Contract Behavior Trait"
  check_solution input (.component principal) spec
  if owner.parent.isSome then
    let [limit] := input.limits.filter (·.child == spec.contract.owner)
      | throw "Expected one parent Access limit"
    unless limit.admits parent_of spec.contract.owner spec.contract.access do
      throw "Endpoint Access exceeds its parent limit"
  unless peer_imports_compatible input.exports (.component principal) spec.contract.access do
    throw "Import lacks a matching admitted provider"
  let mut requires := entry.requires
  for call in spec.contract.contract.calls do
    let targets := catalog.filter fun target =>
      target.checked.toOption.any fun candidate =>
        candidate.contract.route == (call.target, call.mode) &&
          (verify_identity input.structure_rows target candidate).isOk
    let [target] := targets | throw "Expected one matching Endpoint Contract for the call"
    let .ok destination := target.checked | throw "Missing checked call target"
    unless call_admitted spec.contract destination.contract (.component principal) call &&
        (input.check_signature call destination.contract).isSome do
      throw "Call does not meet caller, Access, effect, or signature requirements"
    requires := target.id :: requires
  let calls := spec.contract.contract.calls.map (fun call => (call.target, call.mode))
  return (⟨entry.source, spec.contract.owner, spec.contract.ref.name, spec.formal_contract, spec.formal_solution, calls, spec.formal_access⟩,
    requires)

private def check_spec (input : SpecInput) (catalog : List (Declaration ReviewedContract))
    (entry : Declaration ReviewedContract) : Declaration PublishedSpec :=
  let admission := match entry.checked with
    | .ok spec => admit_spec input catalog entry spec
    | .error reason => .error reason
  match admission with
  | .ok (body, requires) => ⟨entry.id, entry.source, requires, .ok body⟩
  | .error reason => ⟨entry.id, entry.source, entry.requires, .error reason⟩

structure Candidate where
  private mk ::
  formal_specs : Selection PublishedSpec
  applied_hashes : List (String × String)

def compile_declarations (basis : Basis) (input : SpecInput) (entries : List (Declaration ReviewedContract))
    (applied : List (String × String)) : Except BuildFailure Candidate := do
  unless !input.structure_pin.isEmpty && input.structure_pin == basis.published_structure &&
      input.structure_rows.basis.published_model == basis.published_model do throw .compile_failed
  return ⟨select_declarations (entries.map (check_spec input entries)), applied⟩

def Candidate.warnings (candidate : Candidate) : List Warning :=
  candidate.formal_specs.rejected.map RejectedDeclaration.warning

def access : Access where
  imports := [.db_adapter .ro, .db_adapter .rw]
  db.ro := canonInputs .architecture
  db.rw := canonOutputs .architecture ++ canonRecords

def solution_type (_contract : IpcContract access) : Type 1 :=
  (invocation : Invocation Basis) → BuildSolution invocation Candidate

end FormalSpecBuilder
