import stage2_project_model_build

/-! Scope the integration fixture's imported Lean environments to one candidate
    process. The parent still tests every candidate and sees the typed refusal. -/

open Lean Anechoic.Model.Stage2

private structure CandidateEntry where
  module_name : Name
  code : String
  template_id : Option String := none
  deriving FromJson

private def runLean (args : Array String) : IO IO.Process.Output := do
  let lean ← IO.appPath
  IO.Process.output { cmd := lean.toString, args := #["-DwarningAsError=true"] ++ args }

private def imports (entry : CandidateEntry) : IO (List Name) := do
  let (header, _, _) ← Parser.parseHeader (Parser.mkInputContext entry.code entry.module_name.toString)
  return (Elab.headerToImports header (includeInit := false)).toList.map (·.module)

private def compileCandidate (runner : System.FilePath) (entries : List CandidateEntry) : IO (String × String) := do
  let root ← IO.currentDir
  let mut pending ← entries.mapM fun entry => do pure (entry, ← imports entry)
  let mut effective := none
  for _ in [:entries.length] do
    let some (entry, _) := pending.find? (fun (_, dependencies) =>
      !dependencies.any (fun dependency => pending.any (fun (candidate, _) => candidate.module_name == dependency)))
      | return ("manifest_rejected", "Fixture compiler received an import cycle")
    let module_name := entry.module_name.toString
    let source := root / s!"{module_name}.lean"
    let destination := source.withExtension "olean"
    let receipt := source.withExtension "outcome.json"
    IO.FS.writeFile source entry.code
    match ← compile_manifest_addition runLean runner effective entry.module_name source destination receipt with
    | .accepted next => effective := some next
    | .rejected diagnostic => return ("manifest_rejected", diagnostic)
    | .stopped (phase, diagnostic) => return ("compiler_unavailable", s!"{phase}: {diagnostic}")
    pending := pending.filter (fun (candidate, _) => candidate.module_name != entry.module_name)
  let imports := String.join (entries.map fun entry => s!"import {entry.module_name}\n")
  let additions := entries.filterMap fun entry => entry.template_id.map (fun _ => entry.module_name.toString)
  let checks := if additions.isEmpty then "" else
    let modules := String.intercalate ", " (additions.map ("`" ++ ·))
    s!"import model_ownership_checks\nrun_cmd Anechoic.Model.check_compiled_project_templates [{modules}] " ++
      "`Anechoic.ManifestChecks.compiled_atom_parents `Anechoic.ManifestChecks.compiled_project_config_templates\n"
  IO.FS.writeFile "FixtureModel.lean" (imports ++ checks)
  let result ← runLean #["-o", "FixtureModel.olean", "FixtureModel.lean"]
  let diagnostic := result.stdout ++ result.stderr
  if result.exitCode == 0 then return ("accepted", "")
  if result.exitCode == 1 then return ("manifest_rejected", diagnostic)
  return ("compiler_unavailable", diagnostic)

def main (args : List String) : IO Unit := do
  let [input, output, runner] := args | throw (IO.userError "Expected candidate request, outcome and manifest runner")
  let entries : List CandidateEntry ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile input))))
  let (status, diagnostic) ← compileCandidate ⟨runner⟩ entries
  IO.FS.writeFile output (Json.mkObj [("status", .str status), ("diagnostic", .str diagnostic)]).compress
