import SolutionEntry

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

end Solution

run_cmd FormalSpec.check_endpoint_solutions
