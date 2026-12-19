import SolutionImports

open FormalSpec FormalSpec.Api

private def access : Api.Access := {}

private def endpoint (name : String) : ApcContract access where
  input := .call name
  output := Reply (CallError Failure) Warning
  typed_errors := Reply.typed_errors (.invalid_input "invalid request")
  side_effects := .none

structure ExtendedHttpContract (access : Api.Access) extends HttpContract access where
  version : Nat

namespace Contract

def read (binding : IpcBinding) : IpcContract access where
  toApcContract := endpoint "read"
  binding := binding
  call_scope := .process

def write : ImportContract access where
  toApcContract := endpoint "write"
  module_name := "Fixture"
  public_symbol := "write_file"

def health : ExtendedHttpContract access where
  toHttpContract := { toApcContract := endpoint "health", method := "GET", path := "/ready" }
  version := 1

end Contract

namespace Solution

private def write_helper : Unit := ()

@[endpoint] def read : Unit := ()
@[endpoint] def write : Unit := write_helper
@[endpoint] def health : Unit := ()

@[imports] def read.imports : SolutionImports := []
@[imports] def write.imports : SolutionImports := [.module "Fixture"]

end Solution

run_cmd do
  FormalSpec.check_endpoint_solutions (some ["read", "write", "health"])
  FormalSpec.check_solution_imports ``Solution.read "read"
  FormalSpec.check_solution_imports ``Solution.write "write"

/-- error: Endpoint Contracts must match the names declared by their owner -/
#guard_msgs in
run_cmd FormalSpec.check_endpoint_solutions (some ["wrong_manifest"])

example :
    Solution.read.imports.within access = true ∧
    Solution.write.imports.within access = false ∧
    Solution.write.imports.within { imports := [.module "Fixture"] } = true := by decide

def importedSupport : ImportedSupportingEndpoint Solution.write.imports access where
  contract := {
    toApcContract := endpoint "fixture_write"
    module_name := "Fixture"
    public_symbol := "write_file"
  }
  module_declared := by decide

example : Api.ImportPermission.module importedSupport.contract.module_name ∉
    Solution.read.imports := by decide

namespace Mislabelled

@[endpoint] def helper : Unit := ()

end Mislabelled

/-- error: Solution function Mislabelled.helper has no matching Contract Endpoint -/
#guard_msgs in
run_cmd FormalSpec.check_endpoint_solutions

/-- error: Solution Solution.health requires an imports definition Solution.health.imports -/
#guard_msgs in
run_cmd FormalSpec.check_solution_imports ``Solution.health "health"

namespace Solution

def health.imports : SolutionImports := []

end Solution

/-- error: Solution imports Solution.health.imports must be marked @[imports] -/
#guard_msgs in
run_cmd FormalSpec.check_solution_imports ``Solution.health "health"

namespace Invalid

@[endpoint] def health : Unit := ()
@[imports] def health.imports : Nat := 0

end Invalid

/-- error: Solution imports Invalid.health.imports must have type SolutionImports -/
#guard_msgs in
run_cmd FormalSpec.check_solution_imports ``Invalid.health "health"
