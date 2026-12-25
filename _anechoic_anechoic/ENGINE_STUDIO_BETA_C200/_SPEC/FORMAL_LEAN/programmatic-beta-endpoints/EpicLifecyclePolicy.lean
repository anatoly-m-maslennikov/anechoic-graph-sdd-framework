import AtomRevisionPolicy

namespace Anechoic.Programmatic.Endpoint.AtomPolicy

def terminalTaskStatus (status : String) : Bool :=
  Anechoic.Model.atom_status_in_group .ticket status .complete &&
    Anechoic.Model.ticket_role_allows_status .task status

structure EpicChild where
  kind : CarrierKind
  ref : AtomRef
  status : String
  containerAtomId : String
  pathWithinCompanion : String
  direct : Bool
  deriving DecidableEq, Repr

inductive EpicClosure where
  | done | canceled
  deriving DecidableEq, Repr

structure EpicClosurePlan where
  target : EpicClosure
  tasksToCancel : List AtomRef
  deriving DecidableEq, Repr

/-- Selected descendants include each Task's Current revision or its admitted Draft-only revision. -/
def epicArchiveAllowed (selectedDescendantTasks : List Revision) : Bool :=
  selectedDescendantTasks.all (fun task => task.kind == .atom .ticket && terminalTaskStatus task.status)

def planEpicClosure (target : EpicClosure) (selectedDescendantTasks : List Revision) : EpicClosurePlan :=
  ⟨target, (selectedDescendantTasks.filter fun task =>
    task.kind == .atom .ticket && !terminalTaskStatus task.status).map (·.ref)⟩

def inheritEpicChild (predecessor successor : AtomRef) (child : EpicChild) : EpicChild :=
  if child.direct && child.containerAtomId == predecessor.atomId then
    { child with containerAtomId := successor.atomId }
  else child

structure CompanionTree where
  predecessor : AtomRef
  children : List EpicChild
  deriving DecidableEq, Repr

structure EpicInheritancePlan where
  successor : AtomRef
  archivedEpics : List AtomRef
  inheritedChildren : List (AtomRef × EpicChild)
  deriving DecidableEq, Repr

/-- The caller supplies the complete, file-observed companion tree for every matching Epic. -/
def planCompanionInheritance (successor : AtomRef) (predecessors : List CompanionTree)
    (destination : EpicChild → String) (destinationFree : String → Bool) :
    Option EpicInheritancePlan :=
  let owners := predecessors.map (·.predecessor)
  let inherited := predecessors.flatMap fun tree => tree.children.map fun child =>
    (tree.predecessor, inheritEpicChild tree.predecessor successor child)
  let paths := inherited.map (destination ∘ Prod.snd)
  if owners.eraseDups.length == owners.length && !owners.contains successor &&
     paths.eraseDups.length == paths.length &&
     paths.all (fun path => !path.isEmpty && destinationFree path) then
    some ⟨successor, owners, inherited⟩
  else none

theorem inheritedChildKeepsIdentityAndStatus (predecessor successor : AtomRef) (child : EpicChild) :
    (inheritEpicChild predecessor successor child).ref = child.ref ∧
    (inheritEpicChild predecessor successor child).status = child.status := by
  unfold inheritEpicChild
  split <;> exact ⟨rfl, rfl⟩

theorem nestedChildKeepsContainer (predecessor successor : AtomRef) (child : EpicChild)
    (nested : child.direct = false) : inheritEpicChild predecessor successor child = child := by
  simp [inheritEpicChild, nested]

example : epicArchiveAllowed [⟨⟨"task", 1⟩, .atom .ticket, "draft"⟩] = false := by decide

example : epicArchiveAllowed
    [⟨⟨"task", 1⟩, .atom .ticket, "done"⟩, ⟨⟨"nested", 7⟩, .atom .ticket, "canceled"⟩] = true := by decide

example : planEpicClosure .done [⟨⟨"task", 1⟩, .atom .ticket, "done"⟩,
    ⟨⟨"nested", 3⟩, .atom .ticket, "draft"⟩, ⟨⟨"asset", 7⟩, .asset, "active"⟩] =
    ⟨.done, [⟨"nested", 3⟩]⟩ := by decide

example : planCompanionInheritance ⟨"A", 2⟩
    [⟨⟨"A", 1⟩, [⟨.asset, ⟨"asset", 3⟩, "archived", "A", "asset", true⟩]⟩]
    (·.pathWithinCompanion) (fun _ => true) =
    some ⟨⟨"A", 2⟩, [⟨"A", 1⟩],
      [(⟨"A", 1⟩, ⟨.asset, ⟨"asset", 3⟩, "archived", "A", "asset", true⟩)]⟩ := by decide

example : planCompanionInheritance ⟨"B", 1⟩
    [⟨⟨"A", 1⟩, [⟨.atom .ticket, ⟨"child", 1⟩, "active", "A", "child", true⟩]⟩]
    (·.pathWithinCompanion) (fun _ => false) = none := by decide

example : planCompanionInheritance ⟨"B", 1⟩
    [⟨⟨"A", 1⟩, [⟨.atom .ticket, ⟨"child", 1⟩, "active", "A", "child", true⟩]⟩,
     ⟨⟨"C", 1⟩, [⟨.atom .ticket, ⟨"other", 1⟩, "active", "C", "child", true⟩]⟩]
    (·.pathWithinCompanion) (fun _ => true) = none := by decide

end Anechoic.Programmatic.Endpoint.AtomPolicy
