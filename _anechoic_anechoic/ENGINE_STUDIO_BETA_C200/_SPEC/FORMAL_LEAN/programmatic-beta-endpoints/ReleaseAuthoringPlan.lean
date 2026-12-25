import AtomLifecycleModelRules

namespace AtomLifecycle.Solution.Release

open Anechoic.Model Anechoic.Programmatic.Endpoint

/-- Captured from one retained publication and re-read by C218 at dispatch. -/
structure SourceRead where
  path : String
  carrier : String
  revision : AtomPolicy.Revision
  deriving DecidableEq

structure OneCreate where
  destination : AuthoringPlan
  source : SourceRead
  publication : String

private def row (revision : AtomRevision) : AtomPolicy.Revision :=
  ⟨⟨revision.atom_id, revision.version⟩, .atom revision.family, revision.status⟩

def admitsDerivedDraft (mode : AuthoringMode) (plan : OneCreate) (expectedPublication : String)
    (population : List AtomPolicy.Revision) (requiresAdditionalEffects : Bool) : Bool :=
  let source := plan.source.revision
  let created := row plan.destination.revision
  let validSource := fun selector => AtomPolicy.selectAuthoringSource selector population == some source
  !requiresAdditionalEffects && !plan.source.path.isEmpty && !plan.source.carrier.isEmpty &&
    !plan.destination.path.isEmpty && plan.destination.path != plan.source.path &&
    !plan.publication.isEmpty && plan.publication == expectedPublication &&
    source.kind == created.kind && created.status == "draft" &&
    AtomPolicy.validAtomRevisionRef s!"{created.ref.atomId}@{created.ref.version}" &&
    (match mode with
     | .revise selector => validSource selector && created.ref.atomId == source.ref.atomId &&
       AtomPolicy.allocateRevision source.ref.atomId population == some created.ref.version
     | .copy selector => validSource selector && created.ref.version == 1 &&
       !(population.any fun prior => prior.ref.atomId == created.ref.atomId)
     | _ => false)

def ownerRecheck (plan : OneCreate) (currentSource : Option SourceRead)
    (currentPublication : String) (destinationAbsent : Bool) : Bool :=
  currentSource == some plan.source && currentPublication == plan.publication && destinationAbsent

end AtomLifecycle.Solution.Release
