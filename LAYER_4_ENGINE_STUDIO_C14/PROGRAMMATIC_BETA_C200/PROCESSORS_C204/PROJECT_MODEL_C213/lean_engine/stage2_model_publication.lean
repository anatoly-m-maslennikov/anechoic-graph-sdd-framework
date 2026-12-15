import stage2_manifest_admission

namespace Anechoic.Model.Stage2

structure ProjectModelPin where
  canonical_hash : String
  model_hash : String
  deriving BEq, Repr

inductive ModelCompileError where
  | manifest_rejected (diagnostic : String)
  | compiler_unavailable (diagnostic : String)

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
  | repeated_project_manifest_path (path : String)
  | canonical_validation_failed (diagnostic : String)
  | compiler_unavailable (diagnostic : String)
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
    (validation : Except ModelCompileError ProjectModelPin) : ProjectModelBuildDecision :=
  let serving := ServedModel.canonical canonical_hash
  let result := match validation with
    | .error (.manifest_rejected issue) => .failed (.canonical_validation_failed issue) serving
    | .error (.compiler_unavailable issue) => .failed (.compiler_unavailable issue) serving
    | .ok candidate =>
      if all_skipped then .failed .all_manifests_skipped serving
      else if candidate.canonical_hash != canonical_hash then .failed .canonical_basis_changed serving
      else if published == some candidate then .unchanged candidate
      else .publish candidate
  ⟨result, warnings⟩

end Anechoic.Model.Stage2
