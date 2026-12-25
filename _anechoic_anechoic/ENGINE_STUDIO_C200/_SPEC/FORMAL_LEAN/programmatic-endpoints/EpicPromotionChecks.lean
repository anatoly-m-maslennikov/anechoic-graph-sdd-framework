import EpicPromotion

namespace Anechoic.Programmatic.Endpoint
open AtomPolicy

private def scope : Scope := ⟨"p", "r", "i"⟩
private def old : Revision := ⟨⟨"E", 1⟩, .atom .ticket, "active"⟩
private def draft : Revision := ⟨⟨"E", 2⟩, .atom .ticket, "draft"⟩
private def related : Revision := ⟨⟨"F", 3⟩, .atom .ticket, "in_queue"⟩
private def child : EpicChild := ⟨.atom .ticket, ⟨"task", 4⟩, "active", "F", "children/task.md", true⟩
private def args : Value := .object
  [("atom_id", .text "E"), ("version", .integer 2), ("target_status", .text "in_queue")]
private def call : LifecycleCall :=
  ⟨scope, "promotion", ⟨scope, .component .apiBackend, .atomLifecycle,
    atom_lifecycle_change_atom_status.name⟩, lifecycleArguments args⟩
private def found : CompleteEpicDiscovery :=
  ⟨call, "guard", draft, [draft.ref, old.ref, related.ref], [draft, old, related], [related.ref],
    [⟨related.ref, [child]⟩, ⟨old.ref, []⟩]⟩
private def layout : EpicPromotionLayout :=
  ⟨"current/epic.md", (fun ref => "archive/" ++ ref.atomId ++ ".md"), (·.pathWithinCompanion)⟩
private def prepare (discovery : Option CompleteEpicDiscovery) (free : String → Bool := fun _ => true) :=
  prepareEpicPromotion call args discovery layout free

example : prepare (some found) = some
  ⟨draft.ref, [old.ref, related.ref], [(related.ref, { child with containerAtomId := "E" })]⟩ := by decide

example : prepare none = none ∧
  prepare (some { found with trees := [⟨old.ref, []⟩] }) = none ∧
  prepare (some { found with trees := [⟨old.ref, []⟩, ⟨old.ref, []⟩] }) = none ∧
  prepare (some found) (fun path => path != "children/task.md") = none ∧
  prepare (some found) (fun path => path != "archive/F.md") = none ∧
  prepare (some found) (fun path => path != layout.successor) = none ∧
  prepareEpicPromotion call args (some found) { layout with successor := "archive/F.md" }
    (fun _ => true) = none ∧
  prepareEpicPromotion call args (some found) { layout with successor := "children" }
    (fun _ => true) = none := by decide

example : prepare (some { found with call := { call with invocationId := "foreign" } }) = none ∧
  prepare (some { found with source := { draft with ref := ⟨"E", 7⟩ } }) = none ∧
  prepare (some { found with guard := "" }) = none := by decide

example : exactEpicPromotion (.object [("atom_id", .text "E"), ("target_status", .text "in_queue")]) = none ∧
  exactEpicPromotion (.object [("atom_id", .text "E"), ("version", .integer 0),
    ("target_status", .text "in_queue")]) = none := by decide

end Anechoic.Programmatic.Endpoint
