import ReleaseBackendContracts
import C210

/-! Draft-only C206 query-delivery integration for AN-S-5371@4 and
AN-S-5313@8.  This does not alter the Active release contracts. -/
namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.DraftSplitDelivery

open FormalSpec

abbrev inlineBoundary : Nat := 4096
abbrev resultDirectory : String := ".anechoic_tmp/query_results/"

/-- Backend method identities, deliberately not public HTTP paths. -/
inductive BackendMethod where
  | mcpInvoke
  | iweInvoke
  deriving DecidableEq

/-- Private C206 projection of the C201 readiness result plus its selected
Project receipt.  It does not add a C201 endpoint or a public capability. -/
structure C201ScopeReceipt where
  scope : Scope
  project : ProjectReceipt
  ready : Bool
  deriving DecidableEq

/-- One selected query can be used only after the C201 receipt agrees with the
actual Backend binding and the existing Backend readiness predicate. -/
structure ReadySelectedQuery where
  selected : SelectedTool
  c201 : C201ScopeReceipt

private def confirmsReadyProject (context : BackendContext) (receipt : C201ScopeReceipt) : Bool :=
  receipt.ready && receipt.scope == context.access.binding.scope &&
    receipt.project == context.access.binding.receipt && backend_project_ready context

def selectReadyQuery (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (receipt : C201ScopeReceipt) : Option ReadySelectedQuery := do
  if !confirmsReadyProject context receipt then none
  else
    let selected ← selectQuery context input delegation
    if selected.binding.scope == receipt.scope && selected.binding.receipt == receipt.project then
      some ⟨selected, receipt⟩
    else none

/-- This is the proposed, narrow C210 port: exactly one selected-Project
CSV artifact.  It is intentionally not the existing broad `apply_file_effects`
contract and creates no C206 caller grant. -/
structure C210TemporaryCsvRequest where
  scope : Scope
  project : ProjectReceipt
  exchange : String
  relativePath : String
  content : List UInt8

structure C210TemporaryCsvReceipt where
  scope : Scope
  project : ProjectReceipt
  exchange : String
  relativePath : String
  format : String
  complete : Bool
  deriving DecidableEq

structure C210TemporaryCsvPort where
  write : C210TemporaryCsvRequest → Option C210TemporaryCsvReceipt

inductive Response where
  | unchangedOwnerReply (reply : ReceivedOwnerReply)
  | resultFile (path : String) (format : String)
  | backendFailure (error : CallError GatewayFailure)
  | deliveryFailure

def expectedPath (filename : String) : String := resultDirectory ++ filename ++ ".csv"

private def confirmsReceipt (selected : ReadySelectedQuery) (filename : String)
    (receipt : C210TemporaryCsvReceipt) : Bool :=
  !filename.isEmpty && receipt.scope == selected.c201.scope &&
    receipt.project == selected.c201.project && receipt.exchange == selected.selected.request.exchangeId &&
    receipt.relativePath == expectedPath filename && receipt.format == "csv" && receipt.complete

/-- Validate the execution basis before dispatch. Preserve the checked C221
outcome; only its successful terminal reply can enter the delivery split. -/
def routedProviderReply (selected : ReadySelectedQuery) (ports : OwnerPorts) (trace : String) :
    InvocationReply :=
  let target := selected.selected
  let pinned := ports.queryBasis
  if pinned.scope != target.binding.scope || pinned.run != target.request.exchangeId || pinned.dataPin.isEmpty then
    .failed (.internal_error .route_unavailable trace)
  else
    (ports.query target).deliver (checkQueryEnvelope target pinned)
      (.failed (.internal_error .owner_unavailable trace))
      (.failed (.internal_error (.outcome_unknown target.request.exchangeId) trace))

/-- The MCP method executes the selected C221 owner exactly once.  Its only
oversize branch is the proposed scoped C210 write and matching receipt. -/
def mcpMethod (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (c201 : C201ScopeReceipt) (ports : OwnerPorts) (writer : C210TemporaryCsvPort)
    (filename : String) (compactUtf8Bytes : ReceivedOwnerReply → Nat)
    (csvBytes : ReceivedOwnerReply → List UInt8) (trace : String) : Response :=
  match selectReadyQuery context input delegation c201 with
  | none => .backendFailure (.internal_error .route_unavailable trace)
  | some selected => match routedProviderReply selected ports trace with
    | .failed error => .backendFailure error
    | .terminal reply =>
      if replyKind reply.reply != .succeeded || compactUtf8Bytes reply < inlineBoundary then
        .unchangedOwnerReply reply
      else
        let request : C210TemporaryCsvRequest :=
          ⟨selected.c201.scope, selected.c201.project, selected.selected.request.exchangeId,
            expectedPath filename, csvBytes reply⟩
        match writer.write request with
        | some receipt => if confirmsReceipt selected filename receipt then
            .resultFile receipt.relativePath "csv"
          else .deliveryFailure
        | none => .deliveryFailure

/-- IWE shares the exact selected C201/C221 execution but has no writer input,
no file branch, and no replay/fallback/reset transition. -/
def iweMethod (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (c201 : C201ScopeReceipt) (ports : OwnerPorts) (trace : String) : Response :=
  match selectReadyQuery context input delegation c201 with
  | some selected => match routedProviderReply selected ports trace with
    | .terminal reply => .unchangedOwnerReply reply
    | .failed error => .backendFailure error
  | none => .backendFailure (.internal_error .route_unavailable trace)

#check @mcpMethod
#check @iweMethod
#guard (4096 : Nat) == inlineBoundary
#guard BackendMethod.mcpInvoke != BackendMethod.iweInvoke

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.DraftSplitDelivery
