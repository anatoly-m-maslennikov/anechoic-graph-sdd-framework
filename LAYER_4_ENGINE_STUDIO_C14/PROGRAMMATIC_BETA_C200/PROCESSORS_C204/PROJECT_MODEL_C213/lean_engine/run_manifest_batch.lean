import manifest_build

open Lean Anechoic.Model.Stage2

private structure BatchEntry where
  dependencies : ManifestDependencies
  file : String
  ready : Bool
  deriving FromJson

private structure Batch where
  basis : List ManifestDependencies
  entries : List BatchEntry
  deriving FromJson

private def report_skip (entry : ManifestDependencies) (issue : ManifestAdmissionIssue) : Json :=
  let diagnostic := match issue with
    | .rejected diagnostic => diagnostic
    | .unavailable_dependency dependency => s!"imports skipped Declarations: {dependency.path}"
    | .duplicate_module name retained => s!"duplicate Declaration module {name} from {retained.path}"
    | .dependency_cycle waiting =>
      "import cycle or dependency on a cycle; waiting on " ++ String.intercalate ", " (waiting.map ManifestSource.path)
  Json.mkObj [("module", toJson entry.module_name), ("diagnostic", toJson diagnostic)]

def main (args : List String) : IO Unit := do
  let [request, response, scratch] := args
    | throw (IO.userError "Expected batch request, response and output directory")
  let batch : Batch ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile request))))
  let sources ← IO.currentDir
  let lean ← IO.appPath
  let run := fun args => IO.Process.output { cmd := lean.toString, args }
  let roster := batch.entries.map (·.dependencies)
  let candidates := batch.entries.filterMap fun entry =>
    if entry.ready then some (entry.dependencies, entry.file) else none
  let write_result := fun (accepted skipped : List Json) (stopped : Option Json) =>
    IO.FS.writeFile response (Json.mkObj [
      ("accepted", toJson accepted), ("skipped", toJson skipped), ("stopped", toJson stopped)]).compress
  let failure := fun (source phase diagnostic : String) => Json.mkObj [
    ("source", toJson source), ("phase", toJson phase), ("diagnostic", toJson diagnostic)]
  match ← extend_manifest_imports none (batch.basis.map (·.module_name)) with
  | .rejected issue =>
    write_result [] [] (some (failure "Canonical foundation" "load_effective_model" issue))
  | .stopped (phase, issue) =>
    write_result [] [] (some (failure "Canonical foundation" phase issue))
  | .accepted basis =>
    let result ← apply_manifests batch.basis roster candidates basis fun effective entry file => do
      let source := sources / file
      let destination := (System.FilePath.mk scratch / file).withExtension "olean"
      let receipt := destination.withExtension "outcome.json"
      match ← compile_manifest_addition run (sources / "run_canonical_manifest.lean") (some effective)
          entry.module_name source destination receipt with
      | .accepted next => return .accepted next
      | .rejected issue => return .rejected issue
      | .stopped (phase, issue) => return .stopped (failure source.toString phase issue)
    write_result (result.accepted.map (fun entry => toJson entry.module_name))
      (result.skipped.map fun (entry, issue) => report_skip entry issue) result.stopped
