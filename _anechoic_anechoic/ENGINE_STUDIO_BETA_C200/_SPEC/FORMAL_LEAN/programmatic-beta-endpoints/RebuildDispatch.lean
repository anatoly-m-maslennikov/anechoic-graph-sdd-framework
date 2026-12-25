import EngineRuntime
import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

/-- Engine Runtime tracks one attempt in each admitted Project scope and job. -/
inductive NamedRebuildDispatch where
  | idle
  | pending (request : RuntimeRebuildRequest)
  | committed (publication : ProcessorRebuildCommit)
  | failed (request : RuntimeRebuildRequest) (error : ExplicitError)
  | unknown (request : RuntimeRebuildRequest) (error : ExplicitError)
  deriving DecidableEq, Repr

def dispatchNamedRebuild (prior : NamedRebuildDispatch) (runtime : RuntimeState)
    (bindings : List RebuildTargetBinding) (intent : RuntimeRebuildIntent)
    (grant : EndpointGrant) : Option NamedRebuildDispatch :=
  match prior with
  | .idle =>
    if admits request_data_rebuild grant intent.scope (.component .workbench) .engineRuntime request_data_rebuild.name then
      (resolveRebuildTarget runtime bindings intent).map .pending
    else none
  | _ => none

def settleNamedRebuild (dispatch : NamedRebuildDispatch) (publication : ProcessorRebuildCommit) :
    Option NamedRebuildDispatch :=
  match dispatch with
  | .pending request =>
    if acceptsRebuildCommit request.intent request publication then some (.committed publication)
    else none
  | _ => none

/-- The owning Processor reports failure or an unknown commit for the exact request.
    No Result refresh follows either. A new explicit job gets its own idle slot. -/
def settleNamedRebuildFailure (dispatch : NamedRebuildDispatch) (observed : RuntimeRebuildRequest)
    (publisher : Component) (reply : Reply) : Option NamedRebuildDispatch :=
  match dispatch with
  | .pending request =>
    if observed != request || publisher != request.binding.owner ||
        !acceptsReply request_data_rebuild reply then none else
      match reply with
      | .failed error => some (.failed request error)
      | .unknown error => some (.unknown request error)
      | _ => none
  | _ => none

end Anechoic.Programmatic.Endpoint
