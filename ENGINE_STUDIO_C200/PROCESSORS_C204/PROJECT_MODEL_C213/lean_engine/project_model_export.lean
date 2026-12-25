import model_ownership_checks

/-! Emit a Model and an instance-validation catalog from the same compiled
    Project Template declarations. Source admission happens before this step. -/

open Lean Anechoic.Model Anechoic.ManifestChecks

namespace Anechoic.Model

private def project_template_terms (modules : List Name) : Elab.Command.CommandElabM (Array (TSyntax `term)) := do
  let env ← getEnv
  let mut templates := #[]
  for name in modules do
    let some index := env.getModuleIdx? name
      | throwError "Missing compiled Project Config module {name}"
    let #[declaration] := env.header.moduleData[index]!.constants.filter (·.type.isConstOf ``AtomTemplate)
      | throwError "{name}: expected exactly one compiled AtomTemplate"
    templates := templates.push ⟨(mkIdent declaration.name).raw⟩
  return templates

/-- Call from the generated final package module, after its Project imports. -/
def export_compiled_project_model (modules : List Name) : Elab.Command.CommandElabM Unit := do
  unless modules.Nodup do
    throwError "Repeated Project Config module in Model export"
  let additions ← project_template_terms modules
  let templates := mkIdent `effective_project_templates
  Elab.Command.elabCommand (← `(def $templates : List AtomTemplate := [$additions,*]))
  Elab.Command.elabCommand (← `(#eval export_checked_model $templates))

end Anechoic.Model
