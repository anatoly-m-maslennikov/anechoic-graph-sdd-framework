import LifecycleFileBatch
import WorkbenchHandoff
import ServiceRouting

namespace Anechoic.Programmatic.Endpoint

def fileEffectMatches (value : Value) : FileMutation → Bool
  | .create path digest => workbenchText value "operation" == some "create" &&
      workbenchText value "path" == some path.canonicalPath && workbenchText value "sha256" == some digest
  | .edit path _ digest => workbenchText value "operation" == some "edit" &&
      workbenchText value "path" == some path.canonicalPath && workbenchText value "sha256" == some digest
  | .move source destination digest => workbenchText value "operation" == some "move" &&
      workbenchText value "path" == some destination.canonicalPath &&
      workbenchText value "previous_path" == some source.canonicalPath && workbenchText value "sha256" == some digest

def observedFileReceipt (spec : Contract) (value : Value) : Option Value :=
  if spec.name == atom_lifecycle_create_update_atom.name then workbenchField value "receipt"
  else some value

def matchesFileEffects (spec : Contract) (reply : Reply) (mutations : List FileMutation) : Bool :=
  let receipt := match reply with
    | .partiallySucceeded value _ => value
    | _ => reply.payload.bind (observedFileReceipt spec)
  match receipt.bind (fun value => workbenchField value "effects") with
  | some (.array values) =>
    values.length == mutations.length && (values.zip mutations).all (fun (value, plan) => fileEffectMatches value plan)
  | _ => false

def sameError (left right : ExplicitError) : Bool := left.fields == right.fields

def corroboratesLifecycleReply (spec : Contract) (plan : List LifecycleStep)
    (observed : LifecycleSettlement) (reply : Reply) : Bool :=
  let completed := (plan.take observed.confirmed.length).map (fun step => step.mutation)
  match observed, reply with
  | .succeeded _, .succeeded _ => matchesFileEffects spec reply completed
  | .failed [] _ error, .failed reported | .unknown [] error, .unknown reported => sameError error reported
  | .failed (_ :: _) _ error, .partiallySucceeded _ reported
  | .unknown (_ :: _) error, .partiallySucceeded _ reported =>
    sameError error reported && matchesFileEffects spec reply completed
  | _, _ => false

def matchesSelectedLifecycleCall (selected : SelectedTool) (call : LifecycleCall) : Bool :=
  call.scope == selected.binding.scope && call.invocationId == selected.request.exchangeId &&
  call.endpointGrant.caller == .component .apiBackend &&
  call.matchesRequest selected.owner selected.request.arguments

def forwardLifecycleReply (selected : SelectedTool) (response : ReceivedOwnerReply)
    (call : LifecycleCall) (plan : List LifecycleStep) (settlement : LifecycleSettlement) :
    Option ReceivedOwnerReply :=
  if matchesSelectedLifecycleCall selected call &&
      acceptsLifecycleSettlement call selected.owner plan settlement &&
      corroboratesLifecycleReply selected.owner plan settlement response.reply then
    validateOwnerReplyEnvelope selected response
  else none

def forwardLifecycleBatchReply (selected : SelectedTool) (response : ReceivedOwnerReply)
    (batch : LifecycleBatch) (settlement : LifecycleBatchResult) : Option ReceivedOwnerReply :=
  let terminalAgrees := match settlement, response.reply with
    | .committed _, .succeeded _ => matchesFileEffects selected.owner response.reply (batch.writes.map (·.mutation))
    | .failed _ error, .failed reported | .unknown error, .unknown reported => sameError error reported
    | _, _ => false
  if matchesSelectedLifecycleCall selected batch.call && terminalAgrees &&
      acceptsLifecycleBatch selected.owner batch settlement then validateOwnerReplyEnvelope selected response
  else none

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

example : fileEffectMatches (.object [("path", .text "unrelated"), ("operation", .text "move"),
      ("previous_path", .text "old"), ("sha256", .text "bytes-a")]) moveExample = false := by decide

end Anechoic.Programmatic.Endpoint
