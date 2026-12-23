import stage2_validation

open Anechoic.Model Anechoic.Model.Stage2

private def before : String := "## Summary\n\nA fixture Model declaration\n\n## Meaning\n\nDescription\n"
private def inertText : String := "this deliberately is not Lean code"

#guard
  let body := before ++ "\n## Formal Declaration\n\n```lean\n" ++ inertText ++ "\n```\n"
  let diagnostics := revision_diagnostics .spec .model "model_declaration"
    (some "ONT/CONT") canonical_revision_validation true false body
  diagnostics.isEmpty && (model_declaration_source body).toOption == some (inertText ++ "\n")

#guard
  (revision_diagnostics .spec .model "model_declaration" (some "ONT/CONT")
    canonical_revision_validation true false before).any
      (fun issue => issue.location == "Formal Declaration" && issue.message == "Missing section")
