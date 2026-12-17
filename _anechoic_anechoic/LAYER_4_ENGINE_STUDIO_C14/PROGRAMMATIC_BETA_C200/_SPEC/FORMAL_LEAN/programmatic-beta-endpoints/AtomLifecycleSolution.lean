import C200
import C213

open FormalSpec Anechoic.Programmatic

namespace AtomLifecycle.Solution

open Anechoic.Model Anechoic.RelationModel

def resolve_status_move (role from_status to_status : String) :
    Except Api.Failure LifecycleTransition :=
  match find_atom_revision_lifecycle role with
  | none => .error ⟨"unresolved_model_rule", "The admitted Model has no unique lifecycle for this Role."⟩
  | some lifecycle =>
    match find_lifecycle_transition lifecycle from_status to_status with
    | none => .error ⟨"invalid_input", "The admitted Model refuses this Status move."⟩
    | some move => .ok move

theorem status_move_uses_declared_model (from_status : String) :
    uses_declared_model
      (fun lifecycle_role target => (find_atom_revision_lifecycle lifecycle_role).bind
        (fun lifecycle => find_lifecycle_transition lifecycle from_status target))
      (fun lifecycle_role target => (resolve_status_move lifecycle_role from_status target).toOption) := by
  intro lifecycle_role target
  cases source : find_atom_revision_lifecycle lifecycle_role with
  | none => simp [resolve_status_move, source, Except.toOption]
  | some lifecycle =>
    cases move : find_lifecycle_transition lifecycle from_status target <;>
      simp [resolve_status_move, source, move, Except.toOption]

end AtomLifecycle.Solution
