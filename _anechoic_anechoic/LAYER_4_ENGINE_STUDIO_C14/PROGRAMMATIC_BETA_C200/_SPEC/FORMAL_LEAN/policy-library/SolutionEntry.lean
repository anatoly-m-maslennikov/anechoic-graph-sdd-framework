import Lean

namespace FormalSpec

open Lean Elab Command

initialize main_solution_attribute : TagAttribute ←
  registerTagAttribute `main_solution "marks the main Solution for an API Endpoint"

def check_main_solution (solution : Name) (endpoint : String) : CommandElabM Unit := do
  unless solution.getString! == endpoint do
    throwError "main Solution {solution} must match Contract call {endpoint}"
  unless main_solution_attribute.hasTag (← getEnv) solution do
    throwError "main Solution {solution} is missing the main_solution annotation"

def check_solution_binding (binding : Name) (endpoint : String) : CommandElabM Unit := do
  let .defnInfo definition ← getConstInfo binding
    | throwError "{binding} must define a Solution binding"
  let .const solution _ := definition.value
    | throwError "{binding} must bind directly to the main Solution"
  check_main_solution solution endpoint

end FormalSpec
