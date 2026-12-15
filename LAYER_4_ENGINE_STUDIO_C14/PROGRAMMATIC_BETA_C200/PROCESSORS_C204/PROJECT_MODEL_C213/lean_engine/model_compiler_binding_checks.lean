import model_compiler_contract
import stage2_project_model_build

open Anechoic.Model.Stage2 CompilerPilot

theorem bound_all_skipped : all_skipped decide_project_model_build := by
  intro canonical prior warnings candidate
  simp [decide_project_model_build]

theorem bound_validation_error : validation_error decide_project_model_build := by
  intro canonical prior warnings diagnostic
  simp [decide_project_model_build]

theorem bound_compiler_unavailable : compiler_unavailable decide_project_model_build := by
  intro canonical prior skipped warnings diagnostic
  simp [decide_project_model_build]

theorem bound_validated_candidate : validated_candidate decide_project_model_build := by
  intro canonical prior warnings candidate same_basis
  simp [decide_project_model_build, same_basis]

theorem bound_stale_candidate : stale_candidate decide_project_model_build := by
  intro canonical prior warnings candidate stale
  simp [decide_project_model_build, stale]

theorem bound_warnings_preserved : warnings_preserved decide_project_model_build := by
  intro canonical prior all_skipped warnings validation
  rfl

#check build_stage2_project_model
