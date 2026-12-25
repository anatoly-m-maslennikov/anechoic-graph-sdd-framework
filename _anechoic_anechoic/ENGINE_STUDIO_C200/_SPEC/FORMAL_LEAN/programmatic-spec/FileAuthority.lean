import Services

namespace Anechoic.Programmatic

structure FileHandle where
  id : String
  project : String
  runtime : String
  instanceId : String
  caller : Component
  root : String
  mode : Mode
  deriving DecidableEq, Repr

structure PathBinding where
  root : String
  canonicalPath : String
  scope : String
  deriving DecidableEq, Repr

inductive FileMutation where
  | create (target : PathBinding) (digest : String)
  | edit (target : PathBinding) (before after : String)
  | move (source destination : PathBinding) (digest : String)
  deriving DecidableEq, Repr

def FileMutation.access : FileMutation → Access
  | .create .. => .fileCreate
  | .edit .. => .fileEdit
  | .move .. => .fileMove

def FileMutation.paths : FileMutation → List PathBinding
  | .create path _ | .edit path _ _ => [path]
  | .move source destination _ => [source, destination]

def FileMutation.before : FileMutation → List FileEffect
  | .create path _ => [⟨path.canonicalPath, .absent⟩]
  | .edit path digest _ => [⟨path.canonicalPath, .present digest⟩]
  | .move source destination digest =>
    [⟨source.canonicalPath, .present digest⟩, ⟨destination.canonicalPath, .absent⟩]

def FileMutation.after : FileMutation → List FileEffect
  | .create path digest | .edit path _ digest => [⟨path.canonicalPath, .present digest⟩]
  | .move source destination digest =>
    [⟨source.canonicalPath, .absent⟩, ⟨destination.canonicalPath, .present digest⟩]

def canonicalRelativePath (value : String) : Bool :=
  (value.toList.splitOn '/').all fun component =>
    !component.isEmpty && component != ['.'] && component != ['.', '.'] &&
    component.all (fun byte => byte.toNat != 92 && byte.toNat != 0)

def FileMutation.hasDigests : FileMutation → Bool
  | .create _ digest | .move _ _ digest => !digest.isEmpty
  | .edit _ before after => !before.isEmpty && !after.isEmpty

/-- The File Adapter resolves the canonical path and its scope at the admitted
    root. A request pathname alone cannot supply this binding. -/
def admitsPath (handle : FileHandle) (handleId : String) (grant : Grant) (request : AccessRequest)
    (path : PathBinding) : Bool :=
  let scope := request.scope
  [handle.id, scope.project, scope.runtime, scope.instanceId, scope.target, scope.operation].all
    (fun value => !value.isEmpty) && handle.id == handleId && handle.project == scope.project &&
  handle.runtime == scope.runtime && handle.instanceId == scope.instanceId &&
  handle.caller == scope.caller && handle.root == path.root &&
  !path.root.isEmpty && canonicalRelativePath path.canonicalPath && path.scope == scope.target &&
  adapterFor request.action == .fileAdapter && permitsMode handle.mode request.action && admits grant request

def admitsMutation (handle : FileHandle) (handleId : String) (grant : Grant) (request : AccessRequest)
    (plan : FileMutation) (before : List FileEffect) : Bool :=
  let paths := plan.paths
  request.action == plan.access && plan.hasDigests && (paths.map PathBinding.canonicalPath).eraseDups.length == paths.length &&
  paths.all (admitsPath handle handleId grant request) && before == plan.before

def confirmsMutation (plan : FileMutation) (receipt : FileEditReceipt) : Bool :=
  plan.hasDigests && confirmsEdit receipt && receipt.readBack == some plan.after

/-- Verified effects from completed edits remain observable when a later edit fails. -/
def confirmsCompletedPrefix (plans : List FileMutation) (receipts : List FileEditReceipt) : Bool :=
  !receipts.isEmpty && receipts.length < plans.length &&
  (plans.zip receipts).all (fun pair => confirmsMutation pair.1 pair.2)

def moveExample : FileMutation := .move ⟨"repo", "old", "root-scope"⟩
  ⟨"repo", "new", "root-scope"⟩ "bytes-a"

example : confirmsMutation moveExample ⟨some moveExample.after, .verified moveExample.after⟩ = true := by decide

example : confirmsMutation moveExample ⟨some [⟨"new", .present "bytes-a"⟩],
    .verified [⟨"new", .present "bytes-a"⟩]⟩ = false := by decide

example : canonicalRelativePath "/foreign/old" = false := by decide
example : canonicalRelativePath "a/../outside" = false := by decide

example : confirmsMutation moveExample ⟨some moveExample.before, .verified moveExample.before⟩ = false := by decide

end Anechoic.Programmatic
