import stage2_project_model_build

/-! Compile only the exact active Project Config declarations supplied by C213.
    The canonical dependencies are already compiled and receipt-verified. -/
open Lean Anechoic.Model.Stage2

private structure CanonicalModule where
  module_name : Name
  layer : Nat
  deriving FromJson

private structure ProjectDeclaration where
  source : ManifestSource
  module_name : Name
  template_id : String
  viewpoint : Option String
  body : String
  project_parent : Option ManifestSource := none
  deriving FromJson

private structure Request where
  canonical : List CanonicalModule
  declarations : List ProjectDeclaration
  deriving FromJson

private def prepare (request : Request) : IO (List (ManifestDependencies × ModelContribution)) := do
  let layers ← request.canonical.foldlM (init := ({} : Std.HashMap Name ModelLayer)) fun map module => do
    let layer ← match module.layer with
      | 1 => pure ModelLayer.edsl
      | 2 => pure ModelLayer.abstract
      | 3 => pure ModelLayer.project
      | _ => throw (IO.userError "Invalid Canonical Model layer")
    if map.contains module.module_name then throw (IO.userError "Duplicate Canonical Model module")
    pure (map.insert module.module_name layer)
  let layers ← request.declarations.foldlM (init := layers) fun map item => do
    if map.contains item.module_name then throw (IO.userError s!"Duplicate Model module {item.module_name}")
    pure (map.insert item.module_name .project)
  request.declarations.mapM fun item => do
    let entry : ActiveProjectModelDeclaration := ⟨item.source, item.module_name, .project_config,
      item.template_id, item.viewpoint, true, item.body, item.project_parent⟩
    match ← prepare_declaration layers entry with
    | .ok accepted => return accepted
    | .error issues => throw (IO.userError s!"Refused Project declaration {item.source.path}: {reprStr issues}")

private def compile (root runner : System.FilePath) (module : ModelContribution) :
    IO (ManifestStep Unit String) := do
  let relative := module.module_name.toString.splitOn "." |>.foldl (· / ·) ("." : System.FilePath)
  let source := (root / relative).withExtension "lean"
  let target := source.withExtension "olean"
  IO.FS.createDirAll (source.parent.getD root)
  IO.FS.writeFile source module.code
  let lean ← IO.appPath
  let run := fun args => IO.Process.output { cmd := lean.toString, args }
  match ← compile_manifest_module run runner module.module_name source target (target.withExtension "outcome.json") with
  | .compiled => return .accepted ()
  | .manifest_rejected issue => return .stopped s!"{module.source.path}: {issue}"
  | .compiler_failure phase issue => return .stopped s!"{module.source.path}: {phase}: {issue}"

def main (args : List String) : IO Unit := do
  let [input, output, workspace, runner] := args | throw (IO.userError "Expected C213 declaration build paths")
  let request : Request ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile input))))
  unless !request.declarations.isEmpty && (request.declarations.map (·.source.path)).Nodup do
    throw (IO.userError "Expected distinct admitted Project Config paths")
  let candidates ← prepare request
  let known : List ManifestDependencies := request.canonical.map fun item =>
    ⟨⟨item.module_name.toString, none⟩, item.module_name, [], none⟩
  let result ← apply_manifests known (candidates.map Prod.fst) candidates ()
    fun _ _ item => compile ⟨workspace⟩ ⟨runner⟩ item
  if let some issue := result.stopped then throw (IO.userError issue)
  unless result.skipped.isEmpty && result.accepted.length == candidates.length do
    throw (IO.userError s!"Project declaration dependencies did not settle: {toJson result.skipped}")
  IO.FS.writeFile output (toJson (result.accepted.map (·.module_name))).compress
