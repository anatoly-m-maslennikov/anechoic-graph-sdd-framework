import stage2_model_name_selection

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Model name selection case failed: {name}")

private def project (path : String) (name : Lean.Name) (exports : List Lean.Name := [])
    (dependencies : List ManifestSource := []) : ProjectContribution (List Lean.Name) :=
  ⟨⟨⟨path, none⟩, name, exports⟩, dependencies⟩

private def checked (result : Except ModelNameSelectionError Value) : IO Value :=
  IO.ofExcept (result.mapError (fun error => reprStr error))

#eval show IO Unit from do
  let first := project "a.md" `Model.A [`first]
  let later := project "b.md" `Model.A [`later]
  let other := project "c.md" `Model.B
  let duplicate : ManifestWarning :=
    ⟨later.contribution.source, .duplicate_qualified_name `Model.A first.contribution.source⟩
  let normal ← checked (select_project_manifest_names [first, later, other])
  let reversed ← checked (select_project_manifest_names [other, later, first])
  require "first qualified name is independent of discovery order and preserves other names"
    (normal.selected.map (·.contribution.source) == [first.contribution.source, other.contribution.source] &&
      normal.selected.map (·.contribution.source) == reversed.selected.map (·.contribution.source))
  require "duplicate warning gives both source identities"
    (normal.warnings == [duplicate] && reversed.warnings == [duplicate])
  let absent : ManifestSource := ⟨"missing.md", some "AN-C-1@1"⟩
  let invalid_first := { first with project_dependencies := [absent] }
  let replacement ← checked (select_project_manifest_names [later, invalid_first])
  require "an earlier candidate with an unavailable prerequisite cannot win"
    (replacement.selected.map (·.contribution.source) == [later.contribution.source] &&
      replacement.warnings == [⟨first.contribution.source, .unavailable_dependency absent⟩])
  let losing_prerequisite := { other with project_dependencies := [later.contribution.source] }
  let affected ← checked (select_project_manifest_names [later, losing_prerequisite, first])
  let blocked := ManifestWarning.mk other.contribution.source (.unavailable_dependency later.contribution.source)
  require "a dependent with no competing declaration is skipped when its exact prerequisite loses"
    (affected.selected.map (·.contribution.source) == [first.contribution.source] &&
      affected.warnings == [blocked, duplicate])
  let alternate := project "d.md" `Model.B
  let next ← checked (select_project_manifest_names [first, later, losing_prerequisite, alternate])
  require "an unavailable prerequisite removes the earlier candidate for another name"
    (next.selected.map (·.contribution.source) == [first.contribution.source, alternate.contribution.source] &&
      next.warnings == [blocked, duplicate])
  let coupled := { first with project_dependencies := [alternate.contribution.source] }
  let other_duplicate := ManifestWarning.mk alternate.contribution.source
    (.duplicate_qualified_name `Model.B other.contribution.source)
  let coupled_blocked := ManifestWarning.mk first.contribution.source
    (.unavailable_dependency alternate.contribution.source)
  require "report mutually incompatible first choices and their alternates"
    (match select_project_manifest_names [coupled, later, losing_prerequisite, alternate] with
     | .error (.unresolved_name_choices evidence) =>
       evidence == [duplicate, other_duplicate, coupled_blocked, blocked]
     | _ => false)
  let canonical : ModelContribution (List Lean.Name) :=
    ⟨⟨"canonical/a.md", none⟩, `Model.A, [`first]⟩
  let consumer : ModelContribution (List Lean.Name) := ⟨⟨"canonical/b.md", none⟩, `Model.C, []⟩
  let dependency : CanonicalDependency (List Lean.Name) :=
    ⟨`Model.C, `Model.A, `first, (·.contains `first)⟩
  let overlay ← checked (compose_named_model_overlay [canonical, consumer] [dependency] [later, first])
  require "overlay retains only the winning contribution and reports the duplicate"
    (overlay.effective.map (·.source) == [consumer.source, first.contribution.source] &&
      overlay.admission.warnings == [duplicate])
  let rejected_first := { first with contribution := { first.contribution with value := [] } }
  let broken := ManifestWarning.mk first.contribution.source
    (.broken_canonical_dependency consumer.source `first)
  let compatible_later := { later with contribution := { later.contribution with value := [`first] } }
  let next_overlay ← checked (compose_named_model_overlay [canonical, consumer] [dependency]
    [compatible_later, rejected_first])
  require "an unavoidable canonical dependency skips an earlier incompatible contribution"
    (next_overlay.admission.retained == [later.contribution.source] &&
      next_overlay.admission.warnings == [broken])
  let alternative_consumer := project "c.md" `Model.C [] [later.contribution.source]
  require "an override that would change the canonical dependent leaves the conflict explicit"
    (match compose_named_model_overlay [canonical, consumer] [dependency]
        [later, rejected_first, alternative_consumer] with
     | .error (.unresolved_name_choices evidence) => evidence ==
       [⟨alternative_consumer.contribution.source, .unavailable_dependency later.contribution.source⟩,
        duplicate, broken]
     | _ => false)
  IO.println "PASS nine Stage 2 qualified Manifest name controls"
