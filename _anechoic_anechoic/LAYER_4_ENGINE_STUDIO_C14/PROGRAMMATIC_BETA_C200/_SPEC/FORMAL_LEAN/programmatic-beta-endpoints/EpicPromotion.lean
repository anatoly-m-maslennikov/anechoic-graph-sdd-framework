import AtomLifecycle
import LifecycleFileOutcome
import WorkbenchReplySemantics

namespace Anechoic.Programmatic.Endpoint

open AtomPolicy

/-- The Tool constructs this from one guarded Project-file discovery.
    Complete means the covered inventory includes replacement targets
    and the full companion tree of each selected Current Epic. -/
structure CompleteEpicDiscovery where
  call : LifecycleCall
  guard : String
  source : Revision
  epics : List AtomRef
  revisions : List Revision
  replacements : List AtomRef
  trees : List CompanionTree
  deriving DecidableEq, Repr

def exactEpicPromotion (arguments : Value) : Option (AtomRef × Status) := do
  let atomId ← workbenchText arguments "atom_id"
  let some (.integer version) := workbenchField arguments "version" | none
  let requested ← workbenchText arguments "target_status"
  let target ← match requested with
    | "in_queue" => some Status.inQueue
    | _ => none
  if atomId.isEmpty || !validVersion version.toNat then none
  else some (⟨atomId, version.toNat⟩, target)

/-- The Tool resolves these paths during guarded preflight. The archive
    choice uses the admitted Version allocation policy. -/
structure EpicPromotionLayout where
  successor : String
  archive : AtomRef → String
  child : EpicChild → String

/-- The caller names a revision. Only the Tool's verified file discovery
    supplies predecessors and companion files. No writes begin here. -/
def prepareEpicPromotion (call : LifecycleCall) (args : Value)
    (discovery : Option CompleteEpicDiscovery) (layout : EpicPromotionLayout)
    (destinationFree : String → Bool) : Option EpicInheritancePlan := do
  let found ← discovery
  let (requested, target) ← exactEpicPromotion args
  let spec := atom_lifecycle_change_atom_status
  if !(call.matchesRequest spec args) || found.call != call || found.guard.isEmpty ||
      found.source.ref != requested || found.source.family != .ticket ||
      found.source.status != .draft || !(found.epics.contains requested) then none
  else
    let incoming := { found.source with status := target }
    let (_, predecessors) ← planCurrentChange found.source incoming found.replacements found.revisions
    let owners := found.trees.map (·.predecessor)
    if owners.length != predecessors.length || !(predecessors.all found.epics.contains) ||
        !found.trees.all (fun tree => tree.children.all fun child =>
          canonicalRelativePath child.pathWithinCompanion &&
          (!child.direct || child.containerAtomId == tree.predecessor.atomId)) then none
    else
      let trees ← predecessors.mapM fun ref =>
        match found.trees.filter (fun tree => tree.predecessor == ref) with
        | [tree] => some tree
        | _ => none
      let plan ← planCompanionInheritance requested trees layout.child destinationFree
      let destinations := layout.successor :: (plan.archivedEpics.map layout.archive ++
        plan.inheritedChildren.map (layout.child ∘ Prod.snd))
      if destinations.eraseDups.length == destinations.length &&
          destinations.all (fun path => canonicalRelativePath path && destinationFree path &&
            !destinations.any (fun other => (path.toList ++ ['/']).isPrefixOf other.toList)) then
        some plan
      else none

end Anechoic.Programmatic.Endpoint
