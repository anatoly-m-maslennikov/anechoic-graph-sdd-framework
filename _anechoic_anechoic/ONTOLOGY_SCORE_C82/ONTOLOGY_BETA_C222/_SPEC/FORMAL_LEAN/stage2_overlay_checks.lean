import stage2_model_overlay
import stage2_model_publication

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Model overlay case failed: {name}")

private def contribution (path : String) (name : Lean.Name) (exports : List Lean.Name) :
    ModelContribution (List Lean.Name) :=
  ⟨⟨path, none⟩, name, exports⟩

#eval show IO Unit from do
  let base := contribution "canonical/base.md" `Model.Base [`required, `obsolete]
  let user := contribution "canonical/user.md" `Model.User [`user]
  let leaf := contribution "canonical/leaf.md" `Model.Leaf [`leaf]
  let project := contribution "project/new.md" `Model.New [`new]
  let canonical := [base, user, leaf]
  let dependency : CanonicalDependency (List Lean.Name) :=
    ⟨user.qualified_name, base.qualified_name, `required, (·.contains `required)⟩
  let leaf_dependency : CanonicalDependency (List Lean.Name) :=
    ⟨leaf.qualified_name, user.qualified_name, `user, (·.contains `user)⟩
  let dependencies := [dependency, leaf_dependency]
  let good := contribution "project/base.md" base.qualified_name [`required, `added]
  let overlay ← IO.ofExcept (compose_model_overlay canonical dependencies [⟨good, []⟩, ⟨project, []⟩])
  let exported := overlay.effective.find? (·.qualified_name == base.qualified_name)
  require "an override replaces the whole contribution"
    (exported.map (·.value) == some [`required, `added])
  require "unrelated canonical entries and the Project addition survive"
    (overlay.effective.map (·.source) == [user.source, leaf.source, good.source, project.source] &&
      overlay.admission.warnings.isEmpty)
  let bad := contribution "project/base.md" base.qualified_name [`added]
  let fallback ← IO.ofExcept (compose_model_overlay canonical dependencies [⟨bad, []⟩])
  let broken := ManifestWarning.mk bad.source (.broken_canonical_dependency user.source `required)
  require "standalone contribution missing a canonical dependency is skipped"
    (fallback.effective.map (·.source) == canonical.map (·.source) &&
      fallback.admission.retained.isEmpty && fallback.admission.warnings == [broken])
  let settlement := decide_project_model_build "canonical" none fallback.admission
    (.ok ⟨"canonical", "candidate"⟩)
  require "an all-skipped overlay cannot reach publication"
    (settlement.result == .failed .all_manifests_skipped (.canonical "canonical") &&
      settlement.warnings == [broken])
  let dependent ← IO.ofExcept (compose_model_overlay canonical dependencies
    [⟨bad, []⟩, ⟨project, [bad.source]⟩])
  require "losing an override also omits its Project dependents"
    (dependent.admission.retained.isEmpty &&
      dependent.admission.warnings == [broken, ⟨project.source, .unavailable_dependency bad.source⟩])
  let bad_user := contribution "project/user.md" user.qualified_name []
  let cascading ← IO.ofExcept (compose_model_overlay canonical dependencies [⟨bad, []⟩, ⟨bad_user, []⟩])
  require "recheck canonical dependencies restored by skipping another override"
    (cascading.effective.map (·.source) == canonical.map (·.source) &&
      cascading.admission.warnings ==
        [⟨bad_user.source, .broken_canonical_dependency leaf.source `user⟩, broken])
  require "refuse unresolved duplicate Project names before applying overrides"
    (!(compose_model_overlay canonical dependencies [⟨bad, []⟩, ⟨good, []⟩]).isOk)
  let missing_baseline := { dependency with accepts := (·.contains `absent) }
  require "refuse an invalid canonical dependency"
    (!(compose_model_overlay canonical [missing_baseline] [⟨good, []⟩]).isOk)
  IO.println "PASS eight Stage 2 canonical overlay controls"
