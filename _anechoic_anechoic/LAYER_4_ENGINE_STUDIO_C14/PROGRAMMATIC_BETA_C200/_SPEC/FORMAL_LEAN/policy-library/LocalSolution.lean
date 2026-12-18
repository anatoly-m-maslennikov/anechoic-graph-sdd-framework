import PeerContracts
import SolutionEntry

namespace FormalSpec.LocalSolution

open Api

inductive Step (Output : Type) : Type → Type 1 where
  | invoke (target : EndpointRef) {Input Reply : Type} (request : Input)
      (mode : Option AccessMode := none) : Step Output Reply
  | respond (reply : Output) : Step Output Unit

abbrev Body (Output : Type) := Graph (Step Output) DeclaredEffect

def effects (contract : ApcContract access) : List DeclaredEffect :=
  contract.side_effects.declared ++ contract.delegated_effects ++
    contract.schema_effects.map DeclaredEffect.define_db

def conforms (contract : ApcContract access) : Body contract.output → Prop
  | .call (.invoke target (Input := Input) (Reply := Reply) _ mode) next =>
    (∃ call ∈ contract.calls,
      call.target = target ∧ call.mode = mode ∧ call.request = Input ∧ call.reply = Reply) ∧
    ∀ reply, conforms contract (next reply)
  | .call (.respond _) next =>
    match next () with
    | .finish declared => ∀ effect ∈ declared, effect ∈ effects contract
    | _ => False
  | .finish _ => False

def pure_signature (contract : ApcContract access) : Type :=
  contract.input.parameters → contract.output

def graph_signature (contract : ApcContract access) : Type 1 :=
  contract.input.parameters → Body contract.output

def allows_pure (contract : ApcContract access) : Bool :=
  contract.calls.isEmpty && (effects contract).isEmpty

open Lean Meta in
private def check_axioms (name : Name) : MetaM Unit := do
  for used_axiom in ← collectAxioms name do
    unless [``propext, ``Classical.choice, ``Quot.sound].contains used_axiom do
      throwError "Solution checking cannot use axiom {used_axiom}"

open Lean Elab Command in
def assert_closed (name : Name) : CommandElabM Unit :=
  liftTermElabM (check_axioms name)

open Lean Elab Command Meta in
def verify (contract_name solution_name proof_name : Name) : CommandElabM Unit :=
  liftTermElabM do
    let contract ← mkConstWithFreshMVarLevels contract_name
    let solution ← mkConstWithFreshMVarLevels solution_name
    let actual ← inferType solution
    let pure_type ← mkAppM ``pure_signature #[contract]
    let graph_type ← mkAppM ``graph_signature #[contract]
    let mut checked := #[contract_name, solution_name]
    if ← isDefEq actual pure_type then
      let reply ← whnf (← mkAppM ``ApcContract.output #[contract])
      unless reply.getAppFn.isConstOf ``Reply do
        throwError "A direct Solution must return Api.Reply"
      unless ← isDefEq (← mkAppM ``allows_pure #[contract]) (toExpr true) do
        throwError "A direct reply cannot discharge declared calls or effects"
    else
      unless ← isDefEq actual graph_type do
        throwError "Solution has type {actual}, expected the Contract's reply or Solution graph"
      let parameters ← mkAppM ``Request.parameters #[← mkAppM ``ApcContract.input #[contract]]
      let expected ← withLocalDeclD `request parameters fun request => do
        mkForallFVars #[request] (← mkAppM ``conforms #[contract, mkApp solution request])
      let proof ← mkConstWithFreshMVarLevels proof_name
      unless ← isDefEq (← inferType proof) expected do
        throwError "Conformance proof must cover this Contract and every request to this Solution"
      checked := checked.push proof_name
    for name in checked do check_axioms name

end FormalSpec.LocalSolution
