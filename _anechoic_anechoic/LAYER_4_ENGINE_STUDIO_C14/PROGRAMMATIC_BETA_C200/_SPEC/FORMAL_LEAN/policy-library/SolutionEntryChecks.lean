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

@[solution_function] def read : Unit := ()
@[solution_function] def write : Unit := ()
@[solution_function] def health : Unit := ()

@[imports] def read_imports : SolutionImports := []
@[imports] def write_imports : SolutionImports := [.module "Fixture"]

end Solution

run_cmd FormalSpec.check_endpoint_solutions
run_cmd FormalSpec.check_solution_imports ``Solution.read "read"
run_cmd FormalSpec.check_solution_imports ``Solution.write "write"

example : Solution.read_imports.within access = true := by decide
example : Solution.write_imports.within access = false := by decide
example : Solution.write_imports.within { imports := [.module "Fixture"] } = true := by decide

/-- error: Solution Solution.health requires an imports definition Solution.health_imports -/
#guard_msgs in
run_cmd FormalSpec.check_solution_imports ``Solution.health "health"

namespace Solution

def health_imports : SolutionImports := []

end Solution

/-- error: Solution imports Solution.health_imports must be marked @[imports] -/
#guard_msgs in
run_cmd FormalSpec.check_solution_imports ``Solution.health "health"

namespace Invalid

@[solution_function] def health : Unit := ()
@[imports] def health_imports : Nat := 0

end Invalid

/-- error: Solution imports Invalid.health_imports must have type SolutionImports -/
#guard_msgs in
run_cmd FormalSpec.check_solution_imports ``Invalid.health "health"
