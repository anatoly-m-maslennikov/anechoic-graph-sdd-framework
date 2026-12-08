import stage2_manifest_admission

namespace Anechoic.Model.Stage2

structure ProjectModelPin where
  canonical_hash : String
  model_hash : String
  deriving BEq, Repr

inductive ServedModel where
  | canonical (hash : String)
  | project (pin : ProjectModelPin)
  deriving BEq, Repr

structure StartupModelSelection where
  serving : ServedModel
  rebuild_after_canonical_change : Bool

def select_startup_model (canonical_hash : String) (published : Option ProjectModelPin) :
    StartupModelSelection :=
  match published with
  | none => ⟨.canonical canonical_hash, false⟩
  | some pin =>
    if pin.canonical_hash == canonical_hash then ⟨.project pin, false⟩
    else ⟨.canonical canonical_hash, true⟩

inductive ProjectModelBuildError where
  | all_manifests_skipped
  | canonical_validation_failed (diagnostic : String)
  | canonical_basis_changed
  deriving BEq, Repr

inductive ProjectModelBuildResult where
  | no_project_input
  | failed (error : ProjectModelBuildError) (serving : ServedModel)
  | publish (candidate : ProjectModelPin)
  deriving BEq, Repr

structure ProjectModelBuildDecision where
  result : ProjectModelBuildResult
  warnings : List ManifestWarning

def settle_without_project_contributions (canonical_hash : String) (published : Option ProjectModelPin)
    (warnings : List ManifestWarning) : ProjectModelBuildDecision :=
  let serving := (select_startup_model canonical_hash published).serving
  ⟨if warnings.isEmpty then .no_project_input else .failed .all_manifests_skipped serving, warnings⟩

-- The compiler and canonical validator supply the final candidate pin. This
-- decision grants publication only on the canonical basis still in use.
def decide_project_model_build (canonical_hash : String) (published : Option ProjectModelPin)
    (admission : ManifestAdmission) (canonical_validation : Except String ProjectModelPin) :
    ProjectModelBuildDecision :=
  if admission.retained.isEmpty then
    settle_without_project_contributions canonical_hash published admission.warnings
  else
    let serving := (select_startup_model canonical_hash published).serving
    let result :=
      match canonical_validation with
      | .error diagnostic => .failed (.canonical_validation_failed diagnostic) serving
      | .ok candidate =>
        if candidate.canonical_hash == canonical_hash then .publish candidate
        else .failed .canonical_basis_changed serving
    ⟨result, admission.warnings⟩

end Anechoic.Model.Stage2
