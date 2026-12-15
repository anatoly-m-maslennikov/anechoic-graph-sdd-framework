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
  | unchanged (candidate : ProjectModelPin)
  | failed (error : ProjectModelBuildError) (serving : ServedModel)
  | publish (candidate : ProjectModelPin)
  deriving BEq, Repr

structure ProjectModelBuildDecision where
  result : ProjectModelBuildResult
  warnings : List ManifestWarning

def decide_project_model_build (canonical_hash : String) (published : Option ProjectModelPin)
    (all_skipped : Bool) (warnings : List ManifestWarning)
    (validation : Except String ProjectModelPin) : ProjectModelBuildDecision :=
  let serving := (select_startup_model canonical_hash published).serving
  let result :=
    if all_skipped then .failed .all_manifests_skipped serving
    else match validation with
      | .error issue => .failed (.canonical_validation_failed issue) serving
      | .ok candidate =>
        if candidate.canonical_hash != canonical_hash then .failed .canonical_basis_changed serving
        else if published == some candidate then .unchanged candidate
        else .publish candidate
  ⟨result, warnings⟩

end Anechoic.Model.Stage2
