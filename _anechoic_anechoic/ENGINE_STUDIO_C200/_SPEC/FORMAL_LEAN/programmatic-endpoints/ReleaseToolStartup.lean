import RuntimeStart
import ReleaseQueryOwnerSolution

namespace Anechoic.Programmatic.Endpoint.ReleaseToolStartup

open RuntimeProjectAdmission (ConfiguredProject)
open ReleaseQuery (QueryReadBinding)

structure ProjectToolInput where
  project : ConfiguredProject
  controlRoot : String
  foreground : ForegroundReceipt

def ProjectToolInput.scope (input : ProjectToolInput) : Scope :=
  let scope := input.project.boot.scope
  ⟨scope.project, scope.runtime, scope.instanceId⟩

structure StructureSettlement where
  owner : Component
  foreground : ForegroundReceipt
  database : DatabaseTarget
  model : String
  structurePin : String
  commit : String

def StructureSettlement.matches (receipt : StructureSettlement) (input : ProjectToolInput) : Bool :=
  receipt.owner == .projectStructure && receipt.foreground == input.foreground &&
    receipt.database == input.project.boot.database && receipt.model == input.foreground.model &&
    !receipt.structurePin.isEmpty && !receipt.commit.isEmpty

structure OwnerReadOpening where
  credentialRef : String
  admission : DatabaseAdmission
  receipt : DatabaseOpening

def OwnerReadOpening.matches (opening : OwnerReadOpening) (owner : Component)
    (input : ProjectToolInput) : Bool :=
  !opening.credentialRef.isEmpty && opening.admission.originalCaller == owner &&
    opening.admission.observedScope == input.scope &&
    opening.admission.call.database == input.project.boot.database &&
    opening.admission.call.operation == .openConnection .ro &&
    admitsDbOpening opening.admission opening.receipt

/- Query startup needs the C221 RO opening, not a separate DuckDB settings profile.
   C202 admits only a single DuckDB-parsed SELECT on the read path. -/

structure LifecycleVerification where
  projectRoot : String
  controlRoot : String
  foreground : ForegroundReceipt
  structurePin : String
  opening : OwnerReadOpening

def LifecycleVerification.matches (verified : LifecycleVerification) (input : ProjectToolInput)
    (receipt : StructureSettlement) : Bool :=
  verified.projectRoot == input.project.root && verified.controlRoot == input.controlRoot &&
    verified.foreground == input.foreground && verified.structurePin == receipt.structurePin &&
    verified.opening.matches .atomLifecycle input

structure VerifiedTools where
  private mk ::
  lifecycle : LifecycleVerification
  query : QueryReadBinding

def bindTools (input : ProjectToolInput) (state : RuntimeState)
    (structureResult : Option StructureSettlement)
    (verifyLifecycle : StructureSettlement → Option LifecycleVerification)
    (openQuery : Unit → Option OwnerReadOpening) : Option VerifiedTools := do
  if state.config != some input.project.boot || !state.matchesForeground input.foreground ||
      state.foreground != some input.foreground ||
      input.controlRoot != input.project.root ++ "/" ++ input.project.anechoic_folder then none else
    let structureReceipt ← structureResult
    if !structureReceipt.matches input then none else
      let lifecycle ← verifyLifecycle structureReceipt
      if !lifecycle.matches input structureReceipt then none else
        let query ← openQuery ()
        if !query.matches .workbench input || query.credentialRef == lifecycle.opening.credentialRef ||
            query.receipt.connection.handle == lifecycle.opening.receipt.connection.handle then none else
          some ⟨lifecycle, ⟨input.scope, query.credentialRef, input.project.boot.database,
            input.foreground.publication⟩⟩

end Anechoic.Programmatic.Endpoint.ReleaseToolStartup
