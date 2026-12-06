import FileRouting
import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

structure LifecycleCall where
  scope : Scope
  invocationId : String
  endpointGrant : EndpointGrant
  arguments : List LifecycleArgumentToken
  deriving DecidableEq, Repr

def LifecycleCall.matches (call : LifecycleCall) (spec : Contract) : Bool :=
  !call.invocationId.isEmpty && admits spec call.endpointGrant call.scope call.endpointGrant.caller
    spec.owner spec.name &&
    [Component.atomLifecycle, .componentLifecycle, .specBindLifecycle].contains spec.owner

def LifecycleCall.matchesRequest (call : LifecycleCall) (spec : Contract) (arguments : Value) : Bool :=
  call.matches spec && acceptsRequest spec (normalizedLifecycleInput arguments) &&
    lifecycleArguments arguments == call.arguments

structure ScopedLifecycleRead where
  call : LifecycleCall
  handle : FileHandle
  handleId : String
  endpointGrant : EndpointGrant
  pathGrant : Grant
  request : AccessRequest
  observations : List FileEffect
  /-- The File Adapter assigns the read order within this invocation. -/
  ordinal : Nat
  deriving DecidableEq, Repr

def ScopedLifecycleRead.matches (observed : ScopedLifecycleRead) (call : LifecycleCall)
    (spec : Contract) (paths : List PathBinding) (expected : List FileEffect) : Bool :=
  let scope := observed.request.scope
  observed.call == call && observed.request.action == .fileRead &&
  call.scope == ⟨scope.project, scope.runtime, scope.instanceId⟩ &&
  observed.request.scope.caller == spec.owner && observed.request.scope.operation == spec.name &&
  admits read_file observed.endpointGrant call.scope (.component spec.owner) .fileAdapter read_file.name &&
  !paths.isEmpty && paths.all (admitsPath observed.handle observed.handleId observed.pathGrant observed.request) &&
  observed.observations == expected

structure LifecycleWrite where
  mutation : FileMutation
  handle : FileHandle
  handleId : String
  endpointGrant : EndpointGrant
  pathGrant : Grant
  request : AccessRequest
  deriving DecidableEq, Repr

structure LifecycleStep extends LifecycleWrite where
  preflight : ScopedLifecycleRead
  deriving DecidableEq, Repr

def permitsLifecycleAction (spec : Contract) (action : Access) : Bool :=
  match spec.owner, spec.name with
  | .atomLifecycle, "atom_lifecycle_create_update_atom" => [.fileCreate, .fileEdit, .fileMove].contains action
  | .atomLifecycle, "atom_lifecycle_change_atom_status" => [.fileEdit, .fileMove].contains action
  | .componentLifecycle, "rename_component_directory" => action == .fileMove
  | .specBindLifecycle, "edit_spec_bind" => [.fileCreate, .fileEdit].contains action
  | _, _ => false

def LifecycleWrite.admitsAgainst (write : LifecycleWrite) (call : LifecycleCall)
    (spec : Contract) (before : List FileEffect) : Bool :=
  write.request.scope.caller == spec.owner && write.request.scope.operation == spec.name &&
  permitsLifecycleAction spec write.mutation.access &&
  admitsFileEdit write.endpointGrant call.scope write.handle write.handleId write.pathGrant write.request
    write.mutation before

def LifecycleStep.admitted (step : LifecycleStep) (call : LifecycleCall) (spec : Contract) : Bool :=
  step.preflight.matches call spec step.mutation.paths step.mutation.before &&
  step.toLifecycleWrite.admitsAgainst call spec step.preflight.observations

structure CommittedLifecycleStep where
  call : LifecycleCall
  writeHandleId : String
  result : FileEditReceipt
  readBack : ScopedLifecycleRead
  deriving DecidableEq, Repr

def CommittedLifecycleStep.confirms (receipt : CommittedLifecycleStep) (step : LifecycleStep)
    (call : LifecycleCall) (spec : Contract) : Bool :=
  receipt.call == call && receipt.writeHandleId == step.handleId &&
  confirmsMutation step.mutation receipt.result &&
  receipt.readBack.matches call spec step.mutation.paths step.mutation.after

inductive LifecycleSettlement where
  | succeeded (confirmed : List CommittedLifecycleStep)
  | failed (confirmed : List CommittedLifecycleStep) (unchanged : ScopedLifecycleRead) (error : ExplicitError)
  | unknown (confirmed : List CommittedLifecycleStep) (error : ExplicitError)
  deriving Repr

def LifecycleSettlement.confirmed : LifecycleSettlement → List CommittedLifecycleStep
  | .succeeded confirmed | .failed confirmed .. | .unknown confirmed .. => confirmed

def LifecycleSettlement.pending (result : LifecycleSettlement) (plan : List LifecycleStep) :
    List LifecycleStep :=
  match result with
  | .succeeded _ => []
  | _ => plan.drop (result.confirmed.length + 1)

def confirmsPrefix (call : LifecycleCall) (spec : Contract) (planned : List LifecycleStep)
    (confirmed : List CommittedLifecycleStep) : Bool :=
  confirmed.length <= planned.length &&
  (planned.zip confirmed).all (fun (step, receipt) => receipt.confirms step call spec)

def allowsTerminalError (spec : Contract) (completed : List CommittedLifecycleStep)
    (unconfirmed : ResultKind) (error : ExplicitError) : Bool :=
  let kind := if completed.isEmpty then unconfirmed else .partiallySucceeded
  (observedCase spec kind).any (fun branch => validError branch error)

/-- Covers distinct path mutations. A grouped recovery transaction needs its own commit evidence. -/
def acceptsLifecycleSettlement (call : LifecycleCall) (spec : Contract) (planned : List LifecycleStep)
    (result : LifecycleSettlement) : Bool :=
  let confirmed := result.confirmed
  let paths := planned.flatMap (fun step => step.mutation.paths.map (fun path => (path.root, path.canonicalPath)))
  call.matches spec && !planned.isEmpty && paths.eraseDups.length == paths.length &&
  planned.all (fun step => step.admitted call spec) && confirmsPrefix call spec planned confirmed &&
  match result with
  | .succeeded _ => confirmed.length == planned.length
  | .failed _ unchanged error =>
    error.fault != .outcomeUnknown && allowsTerminalError spec confirmed .failed error &&
    (planned[confirmed.length]?).any (fun step =>
      unchanged.matches call spec step.mutation.paths step.mutation.before)
  | .unknown _ error =>
    confirmed.length < planned.length && error.fault == .outcomeUnknown &&
    allowsTerminalError spec confirmed .unknown error

structure DraftNoopImage where
  carrier : PathBinding
  filename : String
  updatedAt : String
  header : String
  content : String
  deriving DecidableEq, Repr

structure DraftNoopEvidence where
  call : LifecycleCall
  selected : AtomPolicy.Revision
  typedDraft : Bool
  digest : String
  original : DraftNoopImage
  prepared : DraftNoopImage
  readStarted : ScopedLifecycleRead
  readFinished : ScopedLifecycleRead
  deriving Repr

def DraftNoopEvidence.confirms (proof : DraftNoopEvidence) (spec : Contract) (arguments : Value) : Bool :=
  let original := proof.original
  let reference := proof.selected.ref
  let untouched : List FileEffect := [⟨original.carrier.canonicalPath, .present proof.digest⟩]
  let edit := (workbenchField arguments "edit").any (conforms 1 (.literalBool true))
  let copy := (workbenchField arguments "copy").any (conforms 1 (.literalBool true))
  proof.call.matchesRequest spec arguments && spec.owner == .atomLifecycle &&
  spec.name == atom_lifecycle_create_update_atom.name && edit && !copy &&
  !reference.atomId.isEmpty && workbenchText arguments "atom_id" == some (exactDraftReference reference) &&
  editDraftAdmitted reference proof.selected proof.typedDraft original.updatedAt
    (workbenchText arguments "expected_updated_at") && original == proof.prepared && !proof.digest.isEmpty &&
  (original.carrier.canonicalPath.toList.splitOn '/').getLast? == some original.filename.toList &&
  proof.readStarted.ordinal < proof.readFinished.ordinal &&
  proof.readStarted.matches proof.call spec [original.carrier] untouched &&
  proof.readFinished.matches proof.call spec [original.carrier] untouched

def DraftNoopEvidence.matchesSource (proof : DraftNoopEvidence) (source : Value) : Bool :=
  let original := proof.original
  let reference := proof.selected.ref
  workbenchText source "atom_id" == some reference.atomId &&
  workbenchText source "ref_id" == some (exactDraftReference reference) &&
  workbenchText source "status" == some "draft" &&
  ((workbenchField source "version").any fun version => match version with
    | .integer value => value == Int.ofNat reference.version
    | _ => false) &&
  workbenchText source "updated_at" == some original.updatedAt &&
  workbenchText source "filename" == some original.filename &&
  workbenchText source "path" == some original.carrier.canonicalPath &&
  workbenchText source "header" == some original.header &&
  workbenchText source "content" == some original.content

/-- An unchanged exact Draft carries read-back evidence alone. It does not open an empty write plan. -/
def confirmsDraftNoopReply (spec : Contract) (proof : DraftNoopEvidence) (arguments : Value)
    (reply : Reply) : Bool :=
  proof.confirms spec arguments &&
  match reply with
  | .succeeded payload =>
    (workbenchField payload "source").any proof.matchesSource &&
    (workbenchField payload "receipt").any (conforms 32
      (.record [("effects", .tuple []), ("read_back", .literalBool true)] []))
  | _ => false

end Anechoic.Programmatic.Endpoint
