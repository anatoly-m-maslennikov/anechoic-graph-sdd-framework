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

private def admission_diagnostic : ManifestAdmissionIssue → String
  | .rejected diagnostic => diagnostic
  | .unavailable_dependency dependency => s!"imports skipped Declarations: {dependency.path}"
  | .duplicate_module name retained => s!"duplicate Declaration module {name} from {retained.path}"
  | .dependency_cycle waiting =>
    "import cycle or dependency on a cycle; waiting on " ++ String.intercalate ", " (waiting.map ManifestSource.path)

private def report_skip (entry : ManifestDependencies) (issue : ManifestAdmissionIssue) : Json :=
  Json.mkObj [("module", toJson entry.module_name), ("diagnostic", toJson (admission_diagnostic issue))]

private def debug_skip (entry : ManifestDependencies) (issue : ManifestAdmissionIssue)
    (receipt : Option String) : Json :=
  let phase := match issue with
    | .rejected _ => "manifest_rejected"
    | _ => "admission"
  let child := match receipt with
    | some path => [("diagnostic_receipt", toJson path)]
    | none => []
  Json.mkObj ([("source", toJson entry.source.path), ("module", toJson entry.module_name),
    ("phase", toJson phase), ("original_diagnostic", toJson (admission_diagnostic issue)),
    ("dependencies", toJson entry)] ++ child)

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
  let write_result := fun (accepted skipped debug : List Json) (stopped : Option Json) =>
    IO.FS.writeFile response (Json.mkObj [
      ("accepted", toJson accepted), ("skipped", toJson skipped), ("stopped", toJson stopped),
      ("debug", toJson debug)]).compress
  let failure := fun (entry : Option ManifestDependencies) (source phase diagnostic : String)
      (receipt : Option String) =>
    let context := match entry with
      | some value => [("module", toJson value.module_name), ("dependencies", toJson value)]
      | none => []
    let isolated := match receipt with
      | some path => [("diagnostic_receipt", toJson path)]
      | none => []
    Json.mkObj ([("source", toJson source), ("phase", toJson phase),
      ("original_diagnostic", toJson diagnostic), ("diagnostic", toJson diagnostic)] ++ context ++ isolated)
  match ← extend_manifest_imports none (batch.basis.map (·.module_name)) with
  | .rejected issue =>
    write_result [] [] [failure none "Canonical foundation" "load_effective_model" issue none]
      (some (failure none "Canonical foundation" "load_effective_model" issue none))
  | .stopped (phase, issue) =>
    write_result [] [] [failure none "Canonical foundation" phase issue none]
      (some (failure none "Canonical foundation" phase issue none))
  | .accepted basis =>
    let result ← apply_manifests batch.basis roster candidates basis fun effective entry file => do
      let source := sources / file
      let destination := (System.FilePath.mk scratch / file).withExtension "olean"
      let receipt := destination.withExtension "outcome.json"
      match ← compile_manifest_module run (sources / "run_canonical_manifest.lean")
          entry.module_name source destination receipt with
      | .compiled =>
        match ← admit_compiled_manifest (some effective) entry.module_name destination with
        | .accepted next => return .accepted next
        | .rejected issue => return .rejected issue
        | .stopped (phase, issue) =>
          return .stopped (failure (some entry) source.toString phase issue (some receipt.toString))
      | .manifest_rejected issue => return .rejected issue
      | .compiler_failure phase issue =>
        return .stopped (failure (some entry) source.toString phase issue (some receipt.toString))
    let debug ← result.skipped.mapM fun (entry, issue) => do
      let receipt := candidates.find? fun (candidate, _) => candidate.source == entry.source
      match receipt with
      | some (_, file) =>
        let path := (System.FilePath.mk scratch / file).withExtension "outcome.json"
        if ← path.pathExists then
          return debug_skip entry issue (some path.toString)
        return debug_skip entry issue none
      | none => return debug_skip entry issue none
    let debug := debug ++ result.stopped.toList
    write_result (result.accepted.map (fun entry => toJson entry.module_name))
      (result.skipped.map fun (entry, issue) => report_skip entry issue) debug result.stopped
