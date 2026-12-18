import LifecycleFileBatch
import WorkbenchHandoff
import ServiceRouting

namespace Anechoic.Programmatic.Endpoint

def sameError (left right : ExplicitError) : Bool := left.fields == right.fields

def matchesSelectedLifecycleCall (selected : SelectedTool) (call : LifecycleCall) : Bool :=
  call.scope == selected.binding.scope && call.invocationId == selected.request.exchangeId &&
  call.endpointGrant.caller == .component .apiBackend &&
  call.matchesRequest selected.owner selected.request.arguments

def forwardDraftNoopReply (selected : SelectedTool) (response : ReceivedOwnerReply)
    (evidence : DraftNoopEvidence) : Option ReceivedOwnerReply :=
  if matchesSelectedLifecycleCall selected evidence.call &&
      confirmsDraftNoopReply selected.owner evidence selected.request.arguments response.reply then
    validateOwnerReplyEnvelope selected response
  else none

def resultMapMatches (value : Value) (expected : List (String × String)) : Bool :=
  match workbenchField value "result_ids" with
  | some (.object fields) => uniqueNames (fields.map Prod.fst) && fields.length == expected.length &&
      expected.all (fun (before, after) =>
        workbenchText (.object fields) before == some after)
  | _ => false

def corroboratesRebuildReply (progress : RebuildRefresh) (reply : Reply) : Bool :=
  match progress.dispatch with
  | .committed observed =>
    observed.request.intent == progress.intent && observed.dataGeneration == progress.state.dataPin &&
    match reply with
    | .succeeded value =>
      completedResultRefresh progress && workbenchText value "target" == some progress.intent.target &&
      resultMapMatches value progress.replacements
    | .partiallySucceeded none error => progress.error == some error.fields
    | _ => false
  | _ => false

def forwardDataRebuildReply (selected : SelectedTool) (response : ReceivedOwnerReply)
    (progress : RebuildRefresh) : Option ReceivedOwnerReply :=
  if selected.owner.owner == .workbench && selected.owner.name == queryRebuild.name &&
      admitsDataRebuildTarget progress.intent.target &&
      progress.intent.scope == selected.binding.scope && progress.intent.jobId == selected.request.exchangeId &&
      workbenchText selected.request.arguments "target" == some progress.intent.target &&
      corroboratesRebuildReply progress response.reply then validateOwnerReplyEnvelope selected response
  else none

def forwardDataRebuildFailure (selected : SelectedTool) (response : ReceivedOwnerReply)
    (dispatch : NamedRebuildDispatch) : Option ReceivedOwnerReply := do
  let (request, expected) ← match dispatch with
    | .failed request error => some (request, Reply.failed error)
    | .unknown request error => some (request, Reply.unknown error)
    | _ => none
  let intent := request.intent
  if selected.owner.owner == .workbench && selected.owner.name == queryRebuild.name &&
      intent.scope == selected.binding.scope && intent.jobId == selected.request.exchangeId &&
      workbenchText selected.request.arguments "target" == some intent.target &&
      replyKind response.reply == replyKind expected &&
      (match response.reply, expected with
       | .failed actual, .failed error | .unknown actual, .unknown error => sameError actual error
       | _, _ => false) then
    validateOwnerReplyEnvelope selected response
  else none

example : rebuildControl.any (fun progress => corroboratesRebuildReply progress
    (.partiallySucceeded none resultRefreshError)) = true := by decide

example : [⟨.io, "refresh_error", "unrelated"⟩, ⟨.sql, "refresh_error", "refresh refused"⟩,
    ⟨.io, "unrelated", "refresh refused"⟩].all (fun error =>
      !(rebuildControl.any (fun progress => corroboratesRebuildReply progress
        (.partiallySucceeded none error)))) = true := by decide

end Anechoic.Programmatic.Endpoint
