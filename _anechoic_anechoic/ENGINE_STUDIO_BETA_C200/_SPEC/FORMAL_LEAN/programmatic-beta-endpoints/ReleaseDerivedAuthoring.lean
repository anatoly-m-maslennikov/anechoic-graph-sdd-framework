import AtomLifecycleContract
import AtomLifecycleSolution
import ReleaseAuthoringPlan

namespace AtomLifecycle.Solution.Release

open Anechoic.Model Anechoic.Programmatic.Endpoint

structure HeldPopulation where
  publication : String
  source : SourceRead
  revisions : List AtomPolicy.Revision

structure DerivedPorts (Request : Type) where
  read : Request → AuthoringBasis → Except (PreflightFailure create_spec) HeldPopulation
  plan : Request → AuthoringBasis → HeldPopulation → CompiledEntity →
    Except (PreflightFailure create_spec) AuthoringPlan
  validatePopulationAndPlacement : HeldPopulation → OneCreate → CompiledEntity →
    Except (PreflightFailure create_spec) Unit
  /-- Hold the writer guard while freshly observing source/publication/destination,
  applying the admission predicate, creating exactly one file, and reading it back. -/
  guardedCreate : OneCreate → (Option SourceRead → String → Bool → Bool) →
    Except (FailureReply create_spec) SavedSource

def solutionType (contract : FormalSpec.Api.ApcContract AtomLifecycle.Contract.access) : Type :=
  AuthoringPorts contract.input.parameters → DerivedPorts contract.input.parameters →
    contract.input.parameters → contract.output

private def matchesSelected (held : HeldPopulation) (selected : AuthoringEditBasis) : Bool :=
  held.source.revision.ref == ⟨selected.revision.atom_id, selected.revision.version⟩ &&
    held.source.revision.status == selected.revision.status &&
    held.source.revision.kind == .atom selected.revision.family

def deriveAndSave {Request : Type} (ports : DerivedPorts Request) (request : Request)
    (basis : AuthoringBasis) (schema : CompiledEntity) : Except (FailureReply create_spec) (AuthoringPlan × SavedSource) := do
  let held ← (ports.read request basis).mapError Subtype.val
  unless basis.selected.any (matchesSelected held) do throw invalid_authoring_basis
  let destination ← (ports.plan request basis held schema).mapError Subtype.val
  let operation : OneCreate := ⟨destination, held.source, held.publication⟩
  unless matches_authoring_entity schema destination.revision &&
      admits_authoring_destination basis.mode basis.selected destination.revision &&
      admitsDerivedDraft basis.mode operation held.publication held.revisions false do
    throw (invalid_model "The selected operation does not admit this single-create plan.")
  -- This port must refuse a Model-required additional effect, not omit it.
  (ports.validatePopulationAndPlacement held operation schema).mapError Subtype.val
  let saved ← ports.guardedCreate operation (ownerRecheck operation)
  pure (destination, saved)

end AtomLifecycle.Solution.Release
