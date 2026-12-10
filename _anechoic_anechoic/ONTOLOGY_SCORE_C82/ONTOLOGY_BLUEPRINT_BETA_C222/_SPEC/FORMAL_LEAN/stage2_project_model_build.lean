import stage2_model_name_selection
import stage2_model_publication

namespace Anechoic.Model.Stage2

structure ActiveModelManifest where
  source : ManifestSource
  family : AtomFamily
  template_id : String
  viewpoint : Option String
  header_valid : Bool
  body : String

private def check_active_manifest (entry : ActiveModelManifest)
    (compile : ManifestSource → String → IO (Except Diagnostic (ProjectContribution Value))) :
    IO (CheckedManifest × Option (ProjectContribution Value)) := do
  let issues := build_diagnostics entry.family .model entry.template_id entry.viewpoint entry.header_valid entry.body
  if !issues.isEmpty then return (⟨entry.source, [], issues⟩, none)
  let code ← IO.ofExcept (formal_lean_source entry.body "Formal Manifest")
  match ← compile entry.source code with
  | .error issue => return (⟨entry.source, [], [issue]⟩, none)
  | .ok result =>
    unless result.contribution.source == entry.source do
      throw (IO.userError s!"Compiler returned a different Manifest source for {entry.source.path}")
    return (⟨entry.source, result.project_dependencies, []⟩, some result)

-- The source reader supplies the complete Active roster. The compiler owns
-- resolved dependency identities and combined canonical validation.
def build_stage2_project_model (canonical_hash : String) (published : Option ProjectModelPin)
    (canonical : List (ModelContribution Value)) (dependencies : List (CanonicalDependency Value))
    (active : List ActiveModelManifest)
    (compile : ManifestSource → String → IO (Except Diagnostic (ProjectContribution Value)))
    (validate_combined : List (ModelContribution Value) → IO (Except String ProjectModelPin)) :
    IO ProjectModelBuildDecision := do
  unless (active.map (·.source.path)).Nodup do
    throw (IO.userError "Repeated Project-relative Manifest path")
  let checked ← active.mapM fun entry => check_active_manifest entry compile
  let admitted ← IO.ofExcept (admit_checked_manifests (checked.map (·.1)))
  let live := Std.HashSet.ofList admitted.retained
  let project := (checked.filterMap (·.2)).filter (fun entry => live.contains entry.contribution.source)
  let overlay ← IO.ofExcept (compose_named_model_overlay canonical dependencies project)
  let admission := { overlay.admission with warnings := admitted.warnings ++ overlay.admission.warnings }
  if admission.retained.isEmpty then
    pure (settle_without_project_contributions canonical_hash published admission.warnings)
  else
    let validation ← validate_combined overlay.effective
    pure (decide_project_model_build canonical_hash published admission validation)

end Anechoic.Model.Stage2
