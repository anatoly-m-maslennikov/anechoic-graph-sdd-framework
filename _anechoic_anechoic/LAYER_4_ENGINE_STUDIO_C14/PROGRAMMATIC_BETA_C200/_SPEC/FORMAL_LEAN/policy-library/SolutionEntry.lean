import Lean
import EndpointContracts

namespace FormalSpec

open Lean Elab Command Meta

initialize solution_function_attribute : TagAttribute ←
  registerTagAttribute `solution_function "marks the Solution function for an API Endpoint"

def check_solution_function (solution : Name) (endpoint : String) : CommandElabM Unit := do
  unless solution.getString! == endpoint do
    throwError "Solution function {solution} must match Contract call {endpoint}"
  let .defnInfo _ ← getConstInfo solution
    | throwError "{solution} must be a Solution function definition"
  unless solution_function_attribute.hasTag (← getEnv) solution do
    throwError "Solution function {solution} is missing the solution_function annotation"

def check_solution_binding (binding : Name) (endpoint : String) : CommandElabM Unit := do
  let .defnInfo definition ← getConstInfo binding
    | throwError "{binding} must define a Solution binding"
  let .const solution _ := definition.value
    | throwError "{binding} must bind directly to the Solution function"
  check_solution_function solution endpoint

private def endpoint_name (contract : Name) : MetaM String := do
  let value ← mkConstWithFreshMVarLevels contract
  forallTelescopeReducing (← inferType value) fun arguments result => do
    let value := mkAppN value arguments
    let name ← match result.getAppFn with
      | .const ``Api.ImportContract _ => mkAppM ``Api.ImportContract.public_symbol #[value]
      | .const protocol _ =>
        let contract ← match protocol with
          | ``Api.ApcContract => pure value
          | ``Api.IpcContract => mkAppM ``Api.IpcContract.toApcContract #[value]
          | ``Api.HttpContract => mkAppM ``Api.HttpContract.toApcContract #[value]
          | ``Api.SoapContract => mkAppM ``Api.SoapContract.toApcContract #[value]
          | _ => throwError "{protocol} is not an Endpoint Contract"
        let request ← mkAppM ``Api.ApcContract.input #[contract]
        mkAppM ``Api.Request.endpoint #[request]
      | _ => throwError "{contract} must return an Endpoint Contract"
    let .lit (.strVal endpoint) ← whnf name
      | throwError "{contract} must declare a fixed call name or import symbol"
    return endpoint

def check_endpoint_solution (contract : Name) : CommandElabM Unit := do
  let endpoint ← liftTermElabM (endpoint_name contract)
  let env ← getEnv
  if env.contains `entrySolution && (env.getModuleIdxFor? `entrySolution).isNone then
    check_solution_binding `entrySolution endpoint
  else
    let solution := Name.mkSimple endpoint
    unless env.contains solution && (env.getModuleIdxFor? solution).isNone do
      throwError "formal Solution must define {endpoint} or bind it as entrySolution"
    check_solution_function solution endpoint

end FormalSpec
