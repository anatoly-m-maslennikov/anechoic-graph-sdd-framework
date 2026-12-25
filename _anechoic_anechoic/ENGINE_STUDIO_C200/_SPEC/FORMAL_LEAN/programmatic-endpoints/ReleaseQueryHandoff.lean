import Stage1BackendSolution
import WorkbenchResultState
import PeerContracts

/-! Inline read-only Studio release query. The full Workbench remains a Draft. -/
namespace Anechoic.Programmatic.Endpoint.ReleaseQuery

open FormalSpec.Api Stage1

private def inlineInput : Input where
  required := [("sql", .text)]
  optional := [("result_format", .literal "json_matrix"), ("result_delivery", .literal "inline")]

def admittedQuery : Contract :=
  { endpointContract queryRun with
    input := inlineInput
    output := match inlinePage [] with
      | .record fields _ => .record (fields.map fun (name, shape) =>
          (name, if name == "has_more" then .literalBool false else shape)) []
      | shape => shape
    cases := [success, failure [.sql, .io, .delivery], uncertainty] }

structure QueryRequest where
  scope : Scope
  exchange : String
  arguments : { value : Value // acceptsRequest admittedQuery value }

structure QueryOutcome where
  scope : Scope
  exchange : String
  reply : { outcome : Reply // acceptsReply admittedQuery outcome }

abbrev TypedReply := GatewayReply QueryOutcome

def c221Access : FormalSpec.Api.Access := { imports := [.db_adapter .ro] }

def queryOwner : ApcContract c221Access where
  input := Request.call admittedQuery.name QueryRequest
  output := TypedReply
  typed_errors := gateway_errors QueryOutcome
  caller := .only [.component (displayName .apiBackend)]
  side_effects := .none

def callFor (owner : String) (contract : ApcContract access) : CallDeclaration :=
  ⟨⟨owner, contract.input.endpoint⟩, contract.input.parameters, contract.output, none⟩

def ownerEntry : ContractEntry := ⟨"C221", c221Access, queryOwner, none⟩

def queryPrincipal : String → Option Caller
  | "C206" => some (.component (displayName .apiBackend))
  | "C207" => some (.component "C207")
  | _ => none

def correlates (request : QueryRequest) (outcome : QueryOutcome) : Bool :=
  request.scope == outcome.scope && !request.exchange.isEmpty && request.exchange == outcome.exchange

end Anechoic.Programmatic.Endpoint.ReleaseQuery
