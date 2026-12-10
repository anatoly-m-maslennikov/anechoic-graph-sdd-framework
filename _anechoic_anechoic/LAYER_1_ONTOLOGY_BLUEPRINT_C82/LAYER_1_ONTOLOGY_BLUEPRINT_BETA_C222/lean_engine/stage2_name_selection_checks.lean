import stage2_model_name_selection

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Model name selection case failed: {name}")

private def project (path : String) (name : Lean.Name) (exports : List Lean.Name := [])
    (dependencies : List ManifestSource := []) : ProjectContribution (List Lean.Name) :=
  ⟨⟨⟨path, none⟩, name, exports⟩, dependencies⟩

#eval show IO Unit from do
  let first := project "a.md" `Model.A [`first]
  let later := project "b.md" `Model.A [`later]
  let other := project "c.md" `Model.B
  let duplicate : ManifestWarning :=
    ⟨later.contribution.source, .duplicate_qualified_name `Model.A first.contribution.source⟩
  let normal ← IO.ofExcept (select_project_manifest_names [first, later, other])
  let reversed ← IO.ofExcept (select_project_manifest_names [other, later, first])
  require "first qualified name is independent of discovery order and preserves other names"
    (normal.selected.map (·.contribution.source) == [first.contribution.source, other.contribution.source] &&
      normal.selected.map (·.contribution.source) == reversed.selected.map (·.contribution.source))
  require "duplicate warning gives both source identities"
    (normal.warnings == [duplicate] && reversed.warnings == [duplicate])
  let absent : ManifestSource := ⟨"missing.md", some "AN-C-1@1"⟩
  let invalid_first := { first with project_dependencies := [absent] }
  let replacement ← IO.ofExcept (select_project_manifest_names [later, invalid_first])
  require "an earlier candidate with an unavailable prerequisite cannot win"
    (replacement.selected.map (·.contribution.source) == [later.contribution.source] &&
      replacement.warnings == [⟨first.contribution.source, .unavailable_dependency absent⟩])
  let incompatible_first := { first with project_dependencies := [later.contribution.source] }
  let same_name ← IO.ofExcept (select_project_manifest_names [incompatible_first, later])
  require "a choice requiring a different declaration of its own name cannot win"
    (same_name.selected.map (·.contribution.source) == [later.contribution.source] &&
      same_name.warnings ==
        [⟨first.contribution.source, .duplicate_qualified_name `Model.A later.contribution.source⟩])
  let losing_prerequisite := { other with project_dependencies := [later.contribution.source] }
  let affected ← IO.ofExcept (select_project_manifest_names [later, losing_prerequisite, first])
  let blocked := ManifestWarning.mk other.contribution.source (.unavailable_dependency later.contribution.source)
  require "a dependent with no competing declaration is skipped when its exact prerequisite loses"
    (affected.selected.map (·.contribution.source) == [first.contribution.source] &&
      affected.warnings == [duplicate, blocked])
  let alternate := project "d.md" `Model.B
  let next ← IO.ofExcept (select_project_manifest_names [first, later, losing_prerequisite, alternate])
  require "an unavailable prerequisite removes the earlier candidate for another name"
    (next.selected.map (·.contribution.source) == [first.contribution.source, alternate.contribution.source] &&
      next.warnings == [duplicate, blocked])
  let coupled := { first with project_dependencies := [alternate.contribution.source] }
  let candidates := [coupled, later, losing_prerequisite, alternate]
  let earliest ← IO.ofExcept (select_project_manifest_names candidates)
  let reversed_coupled ← IO.ofExcept (select_project_manifest_names candidates.reverse)
  require "coupled duplicates keep the earliest source and its exact prerequisite"
    (earliest.selected.map (·.contribution.source) == [first.contribution.source, alternate.contribution.source] &&
      earliest.warnings == [duplicate, blocked])
  require "coupled selection is independent of discovery order"
    (reversed_coupled.selected.map (·.contribution.source) == earliest.selected.map (·.contribution.source) &&
      reversed_coupled.warnings == earliest.warnings)
  let canonical : ModelContribution (List Lean.Name) :=
    ⟨⟨"canonical/a.md", none⟩, `Model.A, [`first]⟩
  let consumer : ModelContribution (List Lean.Name) := ⟨⟨"canonical/b.md", none⟩, `Model.C, []⟩
  let dependency : CanonicalDependency (List Lean.Name) :=
    ⟨`Model.C, `Model.A, `first, (·.contains `first)⟩
  let overlay ← IO.ofExcept (compose_named_model_overlay [canonical, consumer] [dependency] [later, first])
  require "overlay retains only the winning contribution and reports the duplicate"
    (overlay.effective.map (·.source) == [consumer.source, first.contribution.source] &&
      overlay.admission.warnings == [duplicate])
  let rejected_first := { first with contribution := { first.contribution with value := [] } }
  let broken := ManifestWarning.mk first.contribution.source
    (.broken_canonical_dependency consumer.source `first)
  let compatible_later := { later with contribution := { later.contribution with value := [`first] } }
  let next_overlay ← IO.ofExcept (compose_named_model_overlay [canonical, consumer] [dependency]
    [compatible_later, rejected_first])
  require "an unavoidable canonical dependency skips an earlier incompatible contribution"
    (next_overlay.admission.retained == [later.contribution.source] &&
      next_overlay.admission.warnings == [broken])
  let alternative_consumer := project "c.md" `Model.C [] [later.contribution.source]
  let canonical_choice ← IO.ofExcept (compose_named_model_overlay [canonical, consumer] [dependency]
    [later, rejected_first, alternative_consumer])
  require "choose the earliest set that also satisfies canonical dependencies"
    (canonical_choice.admission.retained == [later.contribution.source, alternative_consumer.contribution.source] &&
      canonical_choice.admission.warnings == [broken])
  IO.println "PASS 11 Stage 2 qualified Manifest name controls"
