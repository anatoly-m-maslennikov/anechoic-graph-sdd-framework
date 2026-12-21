import Lean
import EndpointContracts
import Policies

namespace FormalSpec

open Lean Elab Command Meta

initialize endpoint_attribute : TagAttribute ←
  registerTagAttribute `endpoint "marks the function implementing a declared Endpoint"

def check_solution_name (solution : Name) (endpoint : String) : CommandElabM Unit := do
  unless solution.getString! == endpoint do
    throwError "Solution function {solution} must match Contract Endpoint {endpoint}"
  let .defnInfo _ ← getConstInfo solution
    | throwError "{solution} must be a Solution function definition"
  pure ()

def check_endpoint_function (solution : Name) (endpoint : String) : CommandElabM Unit := do
  check_solution_name solution endpoint
  unless endpoint_attribute.hasTag (← getEnv) solution do
    throwError "Solution function {solution} requires @[endpoint]"

private def solution_binding (binding : Name) : CommandElabM Name := do
  let .defnInfo definition ← getConstInfo binding
    | throwError "{binding} must define a Solution binding"
  let .const solution _ := definition.value
    | throwError "{binding} must bind directly to the Solution function"
  return solution

private def endpoint_base? (value : Expr) : MetaM (Option Expr) := do
  let .const structure_name _ := (← whnf (← inferType value)).getAppFn | return none
  let some projections := getPathToBaseStructure? (← getEnv) ``Api.ApcContract structure_name
    | return none
  return some (← projections.foldlM (fun value project => mkAppM project #[value]) value)

open Term in
elab "endpointBase% " contract:term : term => do
  let value ← elabTerm contract none
  let some base ← endpoint_base? value | throwErrorAt contract "Expected an Endpoint Contract"
  return base

private def endpoint_name? (contract : Name) : MetaM (Option String) := do
  let value ← mkConstWithFreshMVarLevels contract
  forallTelescopeReducing (← inferType value) fun arguments _ => do
    let some base ← endpoint_base? (mkAppN value arguments) | return none
    let request ← mkAppM ``Api.ApcContract.input #[base]
    let name ← mkAppM ``Api.Request.endpoint #[request]
    let .lit (.strVal endpoint) ← whnf name
      | throwError "{contract} must declare a fixed Endpoint name"
    return some endpoint

private def is_contract_declaration (name : Name) : Bool :=
  name == `entryContract || match name.getPrefix with
    | .str _ "Contract" => true
    | _ => false

def check_section_definitions (heading source : String) (names : List String) : CommandElabM Unit := do
  let input := Parser.mkInputContext source heading
  let context := { env := ← getEnv, options := ← getOptions : Parser.ParserModuleContext }
  let mut state : Parser.ModuleParserState := {}
  let mut definitions := []
  repeat
    let (command, next, messages) := Parser.parseCommand input context state {}
    if messages.hasErrors then throwError "{heading} has invalid Lean syntax"
    if command.isOfKind `Lean.Parser.Command.eoi then break
    state := next
    if definitions.isEmpty && command.isOfKind `Lean.Parser.Command.open then
      continue
    unless command.isOfKind `Lean.Parser.Command.declaration &&
        command[1].isOfKind `Lean.Parser.Command.definition && command[1][1][0].isIdent do
      throwError "{heading} must contain only definitions"
    let .str .anonymous name := command[1][1][0].getId
      | throwError "{heading} requires an unqualified definition name"
    definitions := name :: definitions
  unless !names.isEmpty && definitions.isPerm names do
    throwError "{heading} must define exactly {names}"

def check_endpoint_solutions (declared_names : Option (List String) := none) : CommandElabM Unit := do
  let env ← getEnv
  let local_declarations := env.constants.map₂.toList
  let definitions := local_declarations.filterMap fun (name, info) =>
    match info with
    | .defnInfo _ => some name
    | _ => none
  let contracts := definitions.filter is_contract_declaration
  let endpoints ← liftTermElabM (show MetaM _ from contracts.filterMapM endpoint_name?)
  if endpoints.isEmpty then
    throwError "formal Solution requires at least one Endpoint Contract"
  unless endpoints.eraseDups == endpoints do
    throwError "formal Contract declares a duplicate Endpoint name"
  if let some names := declared_names then
    unless names == names.eraseDups && names.length == endpoints.length && names.all endpoints.contains do
      throwError "Endpoint Contracts must match the names declared by their owner"
  let tagged := local_declarations.map Prod.fst |>.filter (endpoint_attribute.hasTag env)
  let bound ← if definitions.contains `entrySolution then
    pure [← solution_binding `entrySolution]
  else pure []
  let solutions := (tagged ++ bound).eraseDups
  for solution in solutions do
    let endpoint := solution.getString!
    unless endpoints.contains endpoint do
      throwError "Solution function {solution} has no matching Contract Endpoint"
    check_endpoint_function solution endpoint
  for endpoint in endpoints do
    match solutions.filter (fun solution => solution.getString! == endpoint) with
    | [] => throwError "Contract Endpoint {endpoint} requires a definition marked @[endpoint]"
    | [_] => pure ()
    | _ => throwError "Contract Endpoint {endpoint} has more than one Solution function"

def check_exact_solution_type (solution signature : Name) : CommandElabM Unit :=
  liftTermElabM do
    let actual ← inferType (← mkConstWithFreshMVarLevels solution)
    let signature ← mkConstWithFreshMVarLevels signature
    forallTelescopeReducing (← inferType signature) fun arguments _ => do
      let expected := mkAppN signature arguments
      unless ← isDefEq actual expected do
        throwError "Solution has type {actual}, expected {← whnf expected}"

end FormalSpec
