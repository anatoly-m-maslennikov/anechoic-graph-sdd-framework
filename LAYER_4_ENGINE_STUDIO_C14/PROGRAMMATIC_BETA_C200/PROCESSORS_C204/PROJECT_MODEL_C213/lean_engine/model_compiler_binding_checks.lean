import model_compiler_contract
import stage2_project_model_build

open Anechoic.Model.Stage2 CompilerPilot

-- The declarations resolve directly to the existing Lean implementation.
private theorem serving_matches (canonical : String) (prior : Option ProjectModelPin) :
    (select_startup_model canonical prior).serving = served canonical prior := by
  cases prior with
  | none => rfl
  | some pin =>
    by_cases same : pin.canonical_hash = canonical <;>
      simp [select_startup_model, served, same]

theorem bound_empty_input : empty_input decide_project_model_build := by
  intro canonical prior validation
  rfl

theorem bound_all_skipped : all_skipped decide_project_model_build := by
  intro canonical prior warning warnings validation
  simp [decide_project_model_build, settle_without_project_contributions, serving_matches]

theorem bound_validation_error : validation_error decide_project_model_build := by
  intro canonical prior source sources warnings diagnostic
  simp [decide_project_model_build, serving_matches]

theorem bound_validated_candidate : validated_candidate decide_project_model_build := by
  intro canonical prior source sources warnings candidate same_basis
  simp [decide_project_model_build, same_basis]

theorem bound_stale_candidate : stale_candidate decide_project_model_build := by
  intro canonical prior source sources warnings candidate stale
  simp [decide_project_model_build, serving_matches, stale]

theorem bound_warnings_preserved : warnings_preserved decide_project_model_build := by
  intro canonical prior admission validation
  unfold decide_project_model_build
  split
  · rfl
  · rfl

#check build_stage2_project_model
