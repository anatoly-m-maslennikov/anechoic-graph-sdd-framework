import OwnerHandoff

namespace Anechoic.Programmatic.Endpoint.LifecycleCheck

def fileScope : Scope := ⟨"project-a", "run-a", "i-a"⟩
def fileHandle : FileHandle := ⟨"h1", "project-a", "run-a", "i-a", .atomLifecycle, "repo", .rw⟩
def fileEndpointGrant : EndpointGrant := ⟨fileScope, .component .atomLifecycle, .fileAdapter, apply_file_effects.name⟩

def moveArguments : Value := .object
  [("atom_id", .text "AN-S-1"), ("target_status", .text "ready"), ("version", .integer 2)]

def moveCall : LifecycleCall :=
  ⟨fileScope, "edit-1", ⟨fileScope, .component .apiBackend, .atomLifecycle,
    atom_lifecycle_change_atom_status.name⟩, lifecycleArguments moveArguments⟩

def lifecycleReadFor (call : LifecycleCall) (observations : List FileEffect) : ScopedLifecycleRead :=
  let scope : AccessScope := ⟨fileScope.project, fileScope.runtime, fileScope.instanceId,
    .atomLifecycle, "root-scope", call.endpointGrant.endpoint⟩
  ⟨call, { fileHandle with mode := .ro }, fileHandle.id,
    ⟨fileScope, .component .atomLifecycle, .fileAdapter, read_file.name⟩,
    ⟨scope, .fileAdapter, .fileRead, .ro⟩, ⟨scope, .fileAdapter, .fileRead⟩, observations, 1⟩

def lifecycleRead := lifecycleReadFor moveCall

def lifecycleMove (mutation : FileMutation) : LifecycleStep :=
  let scope : AccessScope := ⟨fileScope.project, fileScope.runtime, fileScope.instanceId,
    .atomLifecycle, "root-scope", moveCall.endpointGrant.endpoint⟩
  ⟨⟨mutation, fileHandle, fileHandle.id, fileEndpointGrant,
    ⟨scope, .fileAdapter, .fileMove, .rw⟩, ⟨scope, .fileAdapter, .fileMove⟩⟩,
    lifecycleRead mutation.before⟩

def lifecycleCommit (mutation : FileMutation) : CommittedLifecycleStep :=
  ⟨moveCall, fileHandle.id, ⟨some mutation.after, .verified mutation.after⟩,
    lifecycleRead mutation.after⟩

def laterMove : FileMutation :=
  .move ⟨"repo", "sibling", "root-scope"⟩ ⟨"repo", "next", "root-scope"⟩ "bytes-b"

def thirdMove : FileMutation :=
  .move ⟨"repo", "third-source", "root-scope"⟩ ⟨"repo", "third-target", "root-scope"⟩ "bytes-c"

example :
  let receipt := lifecycleCommit moveExample
  let earlier := { receipt.readBack with call := { moveCall with invocationId := "earlier" } }
  let foreign := { receipt.readBack with handle := { fileHandle with root := "other-repo" } }
  let step := lifecycleMove moveExample
  let readOnly := { step with handle := { fileHandle with mode := .ro } }
  let missingSource := { receipt.readBack with observations := moveExample.after.drop 1 }
  acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status [step] (.succeeded [receipt]) = true ∧
    [earlier, foreign, missingSource].all (fun readBack =>
      !acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status
        [step] (.succeeded [{ receipt with readBack := readBack }])) = true ∧
    acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status
      [readOnly] (.succeeded [receipt]) = false := by decide

example :
  (acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status
      [lifecycleMove moveExample, lifecycleMove laterMove]
      (.failed [lifecycleCommit moveExample] (lifecycleRead laterMove.before)
        ⟨.conflict, "failed", "The later move failed"⟩) = true) ∧
  (acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status
      [lifecycleMove moveExample, lifecycleMove laterMove]
      (.failed [lifecycleCommit moveExample] (lifecycleRead laterMove.after)
        ⟨.io, "failed", "The later move failed"⟩) = false) ∧
  (let plan := [lifecycleMove moveExample, lifecycleMove laterMove, lifecycleMove thirdMove]
    let result := LifecycleSettlement.unknown [lifecycleCommit moveExample]
      ⟨.outcomeUnknown, "lost", "The later move may have committed"⟩
    acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status plan result = true ∧
      result.pending plan = [lifecycleMove thirdMove]) ∧
  (acceptsLifecycleSettlement moveCall atom_lifecycle_change_atom_status
      [lifecycleMove moveExample] (.unknown [] ⟨.outcomeUnknown, "", "No confirmation"⟩) = false) ∧
  (["remove", "move"].all (fun operation =>
    !conforms 32 (lifecycleReceipt ["move"]) (.object [("read_back", .boolean true), ("effects", .array [
      .object [("operation", .text operation), ("path", .text "new"), ("sha256", .text "bytes-a")]])])) =
      true) := by decide

def batchCapture (phase : CapturePhase) (path : String) (value : FileObservation) :
    CapturedLifecyclePath :=
  ⟨"guard-a", phase, ⟨"repo", path, "root-scope"⟩, value,
    { lifecycleRead [⟨path, value⟩] with ordinal := if phase == .before then 1 else 2 }⟩

def guardedStatusMove : LifecycleBatch :=
  let source : PathBinding := ⟨"repo", "old", "root-scope"⟩
  let destination : PathBinding := ⟨"repo", "new", "root-scope"⟩
  let moving := (lifecycleMove (.move source destination "changed")).toLifecycleWrite
  let request := { moving.request with action := .fileEdit }
  let editing := { moving with
    mutation := .edit source "bytes-a" "changed"
    request := request
    pathGrant := ⟨request.scope, .fileAdapter, .fileEdit, .rw⟩ }
  ⟨moveCall, "guard-a", [editing, moving],
    [batchCapture .before "old" (.present "bytes-a"), batchCapture .before "new" .absent]⟩

def guardedCommit : BatchCommit :=
  ⟨moveCall, "guard-a", guardedStatusMove.writes.map (fun write => (write.handleId, write.mutation)),
    [batchCapture .after "old" .absent, batchCapture .after "new" (.present "changed")]⟩

example :
  (acceptsLifecycleBatch atom_lifecycle_change_atom_status guardedStatusMove
      (.committed guardedCommit) = true) ∧
  (acceptsLifecycleBatch atom_lifecycle_change_atom_status guardedStatusMove
      (.committed { guardedCommit with after := guardedCommit.after.drop 1 }) = false) ∧
  (acceptsLifecycleBatch atom_lifecycle_change_atom_status guardedStatusMove
      (.failed (guardedStatusMove.before.map (fun capture => { capture with phase := .restored }))
        ⟨.io, "write_failed", "Original state must be restored"⟩) =
      false) ∧
  (acceptsLifecycleBatch atom_lifecycle_change_atom_status guardedStatusMove
      (.failed [batchCapture .restored "old" (.present "bytes-a"), batchCapture .restored "new" .absent]
        ⟨.io, "write_failed", "Original state restored"⟩) = true) := by decide

example :
  let grant := { moveCall.endpointGrant with endpoint := atom_lifecycle_create_update_atom.name }
  let createCall := { moveCall with endpointGrant := grant, arguments := lifecycleArguments (.object []) }
  let altered := { moveCall with arguments := [] }
  let wrongAtom : Value := .object
    [("atom_id", .text "AN-S-2"), ("target_status", .text "ready"), ("version", .integer 2)]
  moveCall.matchesRequest atom_lifecycle_change_atom_status moveArguments = true ∧
    createCall.matchesRequest atom_lifecycle_create_update_atom .nullValue = true ∧
    moveCall.matchesRequest atom_lifecycle_change_atom_status wrongAtom = false ∧
    acceptsLifecycleSettlement altered atom_lifecycle_change_atom_status
      [lifecycleMove moveExample] (.succeeded [lifecycleCommit moveExample]) = false := by decide

def noopArguments : Value := .object [("atom_id", .text "AN-S-1@2-draft"), ("edit", .boolean true),
    ("expected_updated_at", .text "previous"), ("header", .object [("relations", .array [])])]

def noopSpec := atom_lifecycle_create_update_atom

def noopEvidence : DraftNoopEvidence :=
  let grant := { moveCall.endpointGrant with endpoint := noopSpec.name }
  let call := { moveCall with endpointGrant := grant, arguments := lifecycleArguments noopArguments }
  let carrier : PathBinding := ⟨"repo", "drafts/AN-S-1@2-draft-SPEC--example.md", "root-scope"⟩
  let original : DraftNoopImage := ⟨carrier, "AN-S-1@2-draft-SPEC--example.md", "previous", "header", "body"⟩
  let readBack := lifecycleReadFor call [⟨carrier.canonicalPath, .present "sealed-bytes"⟩]
  ⟨call, ⟨⟨"AN-S-1", 2⟩, .atom .spec, "draft"⟩, true, "sealed-bytes", original, original,
    readBack, { readBack with ordinal := 2 }⟩

def noopReply (updatedAt : String) (effects : List Value := []) : Reply :=
  let fields : List (String × Value) := [("source", .object [("atom_id", .text "AN-S-1"),
    ("ref_id", .text "AN-S-1@2-draft"), ("status", .text "draft"), ("version", .integer 2),
    ("updated_at", .text updatedAt), ("filename", .text "AN-S-1@2-draft-SPEC--example.md"),
    ("path", .text "drafts/AN-S-1@2-draft-SPEC--example.md"), ("header", .text "header"), ("content", .text "body")])]
  let extra : List (String × Value) :=
    if effects.isEmpty then [] else [("receipt", .object [("effects", .array effects)])]
  .succeeded (.object (fields ++ extra))

example :
  (confirmsDraftNoopReply noopSpec noopEvidence noopArguments (noopReply "previous") = true) ∧
  ([noopReply "later", noopReply "previous" [.nullValue]].all (fun reply =>
      !confirmsDraftNoopReply noopSpec noopEvidence noopArguments reply) = true) ∧
  (let wrongSource := { noopEvidence with prepared := { noopEvidence.prepared with content := "change" } }
    let previousCall := { noopEvidence.call with invocationId := "earlier" }
    let stale := { noopEvidence with readFinished := { noopEvidence.readFinished with call := previousCall } }
    let replay := { noopEvidence with readFinished := noopEvidence.readStarted }
    [wrongSource, stale, replay].all (fun evidence =>
      !confirmsDraftNoopReply noopSpec evidence noopArguments (noopReply "previous")) = true) := by decide

example :
  let changedArgs : Value := .object [("atom_id", .text "AN-S-1@2-draft"), ("edit", .boolean true),
    ("expected_updated_at", .text "previous"), ("header", .object [("relations", .array [.text "changed"])])]
  let staleArgs : Value := .object [("atom_id", .text "AN-S-1@2-draft"), ("edit", .boolean true),
    ("expected_updated_at", .text "earlier")]
  let call := { noopEvidence.call with arguments := lifecycleArguments staleArgs }
  let staleProof := { noopEvidence with
    call := call
    readStarted := { noopEvidence.readStarted with call := call }
    readFinished := { noopEvidence.readFinished with call := call } }
  confirmsDraftNoopReply noopSpec noopEvidence changedArgs (noopReply "previous") = false ∧
    confirmsDraftNoopReply noopSpec staleProof staleArgs (noopReply "previous") = false ∧
    acceptsLifecycleSettlement noopEvidence.call noopSpec [] (.succeeded []) = false := by decide

example :
  let binding : ProjectBinding := ⟨noopEvidence.call.scope, "prefix", "project-name", .shared "/project-a"⟩
  let request : RequestedTool := ⟨noopSpec.name, noopEvidence.call.invocationId, noopArguments, none, none⟩
  let selected : SelectedTool := ⟨binding, noopSpec, .component .mcp, request, true⟩
  let response : ReceivedOwnerReply := ⟨.atomLifecycle, noopSpec.name, request.exchangeId,
    binding.receipt, noopReply "previous"⟩
  let changedArgs := { selected with request := { request with arguments := .object [] } }
  let changedExchange := { selected with request := { request with exchangeId := "another-exchange" } }
  let emptyExchange := { selected with request := { request with exchangeId := "" } }
  let changedScope := { selected with binding := { binding with scope := { binding.scope with project := "other" } } }
  (forwardDraftNoopReply selected response noopEvidence).isSome = true ∧
    (validateOwnerReplyEnvelope emptyExchange { response with exchangeId := "" }).isNone = true ∧
    [changedArgs, changedExchange, changedScope].all (fun selection =>
      (forwardDraftNoopReply selection response noopEvidence).isNone) = true := by decide

end Anechoic.Programmatic.Endpoint.LifecycleCheck
