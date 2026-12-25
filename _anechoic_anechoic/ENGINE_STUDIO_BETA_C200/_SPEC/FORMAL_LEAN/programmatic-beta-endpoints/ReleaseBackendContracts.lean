import ReleaseCandidateRouting

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec.Api

structure OwnerPorts where
  lifecycle : SelectedTool → OwnerObservation
  query : SelectedTool → ForwardObservation QueryOwnerEnvelope
  queryBasis : WorkbenchRunBasis

def invoke (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (ports : OwnerPorts) (trace : String) : InvocationReply :=
  if input.request.name == queryRun.name then
    forwardQuery context input delegation ports.queryBasis ports.query trace
  else
    invoke_lifecycle_owner context input delegation ports.lifecycle trace

def releaseBackendAccess : FormalSpec.Api.Access :=
  { backend_access with calls := backend_access.calls ++ [ReleaseQuery.ownerEntry.ref] }

def releaseCatalog : HttpContract releaseBackendAccess where
  method := backend_catalog_contract.method
  path := backend_catalog_contract.path
  caller := backend_catalog_contract.caller
  input := backend_catalog_contract.input
  output := backend_catalog_contract.output
  typed_errors := backend_catalog_contract.typed_errors
  side_effects := .none

def releaseInvoke : HttpContract releaseBackendAccess where
  method := backend_invoke_contract.method
  path := backend_invoke_contract.path
  caller := backend_invoke_contract.caller
  input := backend_invoke_contract.input
  output := backend_invoke_contract.output
  typed_errors := backend_invoke_contract.typed_errors
  side_effects := .none
  calls := backend_invoke_contract.calls ++ [ReleaseQuery.callFor "C221" ReleaseQuery.queryOwner]
  delegated_effects := [.write_files]

def releaseHealth : HttpContract releaseBackendAccess where
  method := backend_health_contract.method
  path := backend_health_contract.path
  caller := backend_health_contract.caller
  input := backend_health_contract.input
  output := backend_health_contract.output
  typed_errors := backend_health_contract.typed_errors
  side_effects := .none

def catalogSolutionType (contract : HttpContract releaseBackendAccess) : Type :=
  BackendContext → contract.input.parameters → String → contract.output

def invokeSolutionType (contract : HttpContract releaseBackendAccess) : Type :=
  BackendContext → contract.input.parameters → EndpointGrant → OwnerPorts → String → contract.output

example : catalogSolutionType releaseCatalog := readCatalog
example : invokeSolutionType releaseInvoke := invoke

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
