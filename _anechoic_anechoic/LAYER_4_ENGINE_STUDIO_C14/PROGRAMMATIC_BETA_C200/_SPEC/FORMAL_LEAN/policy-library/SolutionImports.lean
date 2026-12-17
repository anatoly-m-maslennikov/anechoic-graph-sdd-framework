import SolutionEntry

namespace FormalSpec

open Lean Elab Command Meta

initialize imports_attribute : TagAttribute ←
  registerTagAttribute `imports "marks a Solution or test package import declaration"

abbrev SolutionImports := List Api.ImportPermission

def SolutionImports.within (declared : SolutionImports) (access : Api.Access) : Bool :=
  declared.all access.imports.contains

def check_imports_definition (imports : Name) : CommandElabM Unit := do
  let .defnInfo definition ← getConstInfo imports
    | throwError "Imports {imports} must be a definition"
  unless imports_attribute.hasTag (← getEnv) imports do
    throwError "Solution imports {imports} must be marked @[imports]"
  unless ← liftTermElabM (isDefEq definition.type (mkConst ``SolutionImports)) do
    throwError "Solution imports {imports} must have type SolutionImports"

def check_imports_module (module : Name) : CommandElabM Unit := do
  let env ← getEnv
  let some index := env.getModuleIdx? module
    | throwError "Missing compiled imports module {module}"
  let candidates := env.header.moduleData[index]!.constants.toList.filter fun declaration =>
    imports_attribute.hasTag env declaration.name || (match declaration.name with
      | .str _ name => name.endsWith "_imports"
      | _ => false)
  if candidates.isEmpty then
    throwError "Module {module} must declare at least one list marked @[imports]"
  for declaration in candidates do
    check_imports_definition declaration.name

def check_solution_imports (solution : Name) (endpoint : String) : CommandElabM Unit := do
  check_solution_function solution endpoint
  let imports := Name.str solution.getPrefix (endpoint ++ "_imports")
  unless (← getEnv).contains imports do
    throwError "Solution {solution} requires an imports definition {imports}"
  check_imports_definition imports

end FormalSpec
