import SolutionEntry

namespace FormalSpec

open Lean Elab Command Meta

initialize imports_attribute : TagAttribute ←
  registerTagAttribute `imports "marks the direct implementation imports of a Solution"

abbrev SolutionImports := List Api.ImportPermission

def SolutionImports.within (declared : SolutionImports) (access : Api.Access) : Bool :=
  declared.all access.imports.contains

def check_solution_imports (solution : Name) (endpoint : String) : CommandElabM Unit := do
  check_solution_function solution endpoint
  let imports := Name.str solution.getPrefix (endpoint ++ "_imports")
  let some (.defnInfo definition) := (← getEnv).find? imports
    | throwError "Solution {solution} requires an imports definition {imports}"
  unless imports_attribute.hasTag (← getEnv) imports do
    throwError "Solution imports {imports} must be marked @[imports]"
  unless ← liftTermElabM (isDefEq definition.type (mkConst ``SolutionImports)) do
    throwError "Solution imports {imports} must have type SolutionImports"

end FormalSpec
