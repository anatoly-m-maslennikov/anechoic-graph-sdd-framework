import LifecycleFileOutcome

namespace Anechoic.Programmatic.Endpoint

inductive CapturePhase where
  | before | after | restored
  deriving DecidableEq, Repr

structure CapturedLifecyclePath where
  guard : String
  phase : CapturePhase
  path : PathBinding
  observation : FileObservation
  evidence : ScopedLifecycleRead
  deriving DecidableEq, Repr

abbrev FileImage := List (PathBinding × FileObservation)

def scopedFileImage (call : LifecycleCall) (spec : Contract) (guard : String) (phase : CapturePhase)
    (paths : List PathBinding)
    (captures : List CapturedLifecyclePath) : Option FileImage :=
  if captures.map (·.path) == paths && captures.all (fun c =>
     c.guard == guard && c.phase == phase && c.evidence.matches call spec [c.path] [⟨c.path.canonicalPath, c.observation⟩]) then
    some (captures.map (fun c => (c.path, c.observation)))
  else none

def advanceFileImage (call : LifecycleCall) (spec : Contract) (image : FileImage)
    (write : LifecycleWrite) : Option FileImage := do
  let before ← write.mutation.paths.mapM fun path =>
    (image.lookup path).map fun observation => FileEffect.mk path.canonicalPath observation
  if !(write.admitsAgainst call spec before) then none
  else
    let after := write.mutation.paths.zip (write.mutation.after.map FileEffect.observation)
    some (image.map fun (path, observed) => (path, (after.lookup path).getD observed))

structure LifecycleBatch where
  call : LifecycleCall
  guard : String
  writes : List LifecycleWrite
  before : List CapturedLifecyclePath
  deriving DecidableEq, Repr

structure BatchCommit where
  call : LifecycleCall
  guard : String
  writes : List (String × FileMutation)
  after : List CapturedLifecyclePath
  deriving DecidableEq, Repr

inductive LifecycleBatchResult where
  | committed (commit : BatchCommit)
  | failed (unchanged : List CapturedLifecyclePath) (error : ExplicitError)
  | unknown (error : ExplicitError)
  deriving Repr

def LifecycleBatch.paths (batch : LifecycleBatch) : List PathBinding :=
  (batch.writes.flatMap (·.mutation.paths)).eraseDups

/-- Status changes and their predecessor or companion effects share this guarded outcome. -/
def acceptsLifecycleBatch (spec : Contract) (batch : LifecycleBatch)
    (result : LifecycleBatchResult) : Bool :=
  batch.call.matches spec && !batch.guard.isEmpty && !batch.writes.isEmpty &&
  let physicalPaths := batch.paths.map (fun path => (path.root, path.canonicalPath))
  physicalPaths.eraseDups.length == physicalPaths.length &&
  let followsPreflight := fun captures : List CapturedLifecyclePath =>
    captures.all (fun capture => batch.before.all (fun prior => prior.evidence.ordinal < capture.evidence.ordinal))
  (scopedFileImage batch.call spec batch.guard .before batch.paths batch.before).any fun before =>
    (batch.writes.foldlM (advanceFileImage batch.call spec) before).any fun after =>
      match result with
      | .committed receipt =>
        receipt.call == batch.call && receipt.guard == batch.guard && followsPreflight receipt.after &&
        receipt.writes == batch.writes.map (fun write => (write.handleId, write.mutation)) &&
        scopedFileImage batch.call spec batch.guard .after batch.paths receipt.after == some after
      | .failed unchanged error =>
        followsPreflight unchanged &&
        scopedFileImage batch.call spec batch.guard .restored batch.paths unchanged == some before &&
        allowsTerminalError spec [] .failed error
      | .unknown error => allowsTerminalError spec [] .unknown error

end Anechoic.Programmatic.Endpoint
