import stage2_model_publication

namespace Anechoic.Model.Stage2

inductive ModelLayer where
  | edsl | abstract | project

structure ModelContribution where
  source : ManifestSource
  module_name : Lean.Name
  layer : ModelLayer
  code : String
  template_id : Option String := none

structure ActiveProjectModelDeclaration where
  source : ManifestSource
  module_name : Lean.Name
  family : AtomFamily
  template_id : String
  viewpoint : Option String
  header_valid : Bool
  body : String
  project_parent : Option ManifestSource := none

private def declaration_dependencies (entry : ActiveProjectModelDeclaration) (imports : List Lean.Name) :
    ManifestDependencies :=
  ⟨entry.source, entry.module_name, imports, entry.project_parent⟩

private def standard_module (name : Lean.Name) : Bool :=
  [`Init, `Lean, `Std].contains name.getRoot

private def project_import_admitted : ModelLayer → Bool
  | .abstract | .project => true
  | .edsl => false

private def prepare_declaration (layers : Std.HashMap Lean.Name ModelLayer) (entry : ActiveProjectModelDeclaration) :
    IO (Except (List ManifestWarning) (ManifestDependencies × ModelContribution)) := do
  let issues := build_diagnostics entry.family .model entry.template_id entry.viewpoint entry.header_valid entry.body
  if !issues.isEmpty then return .error (issues.map (manifest_diagnostic entry.source))
  if entry.family != .project_config then
    return .error [manifest_diagnostic entry.source
      ⟨"Header", .error, "Expected a Project Config Declaration"⟩]
  match model_declaration_source entry.body with
  | .error issue =>
    return .error [manifest_diagnostic entry.source ⟨"Formal Declaration", .error, issue⟩]
  | .ok code =>
    let input := Lean.Parser.mkInputContext code entry.source.path
    let (header, _, messages) ← Lean.Parser.parseHeader input
    if messages.hasErrors then
      let rendered ← messages.toList.mapM (m := BaseIO) Lean.Message.toString
      let diagnostic := String.intercalate "\n" rendered
      return .error [manifest_diagnostic entry.source ⟨"Formal Declaration", .error, diagnostic⟩]
    let imports := (Lean.Elab.headerToImports header (includeInit := false)).toList.map (·.module)
    if standard_module entry.module_name then
      return .error [manifest_diagnostic entry.source
        ⟨"Formal Declaration", .error, s!"Reserved Lean standard module {entry.module_name}"⟩]
    if !(decide imports.Nodup) then
      return .error [manifest_diagnostic entry.source ⟨"Formal Declaration", .error, "Duplicate Declaration import"⟩]
    if let some target := imports.find? (fun name =>
        standard_module name || !(layers[name]?.any project_import_admitted)) then
      return .error [manifest_diagnostic entry.source
        ⟨"Formal Declaration", .error, s!"Import {target} is outside the admitted Model layer dependencies"⟩]
    return .ok (declaration_dependencies entry imports,
      ⟨entry.source, entry.module_name, .project, code, some entry.template_id⟩)

private def admission_warning (entry : ManifestDependencies) : ManifestAdmissionIssue → ManifestWarning
  | .rejected issue => manifest_diagnostic entry.source ⟨"Formal Declaration", .error, issue⟩
  | .unavailable_dependency provider => ⟨entry.source, .unavailable_dependency provider⟩
  | .duplicate_module name provider => ⟨entry.source, .duplicate_module name provider⟩
  | .dependency_cycle waiting => ⟨entry.source, .dependency_cycle waiting⟩

private def check_model (compile_model : List ModelContribution → IO (Except ModelCompileError ProjectModelPin))
    (model : List ModelContribution) : IO (Except ModelCompileError ProjectModelPin) := do
  try compile_model model
  catch error => return .error (.compiler_unavailable error.toString)

-- One compiler validates the effective Model and the declared source Template of each Declaration.
-- The canonical base is validated before any Project extension is attempted.
def build_stage2_project_model (canonical_hash : String) (serving : ServedModel)
    (canonical : List ModelContribution) (active : List ActiveProjectModelDeclaration)
    (compile_model : List ModelContribution → IO (Except ModelCompileError ProjectModelPin)) :
    IO ProjectModelBuildDecision := do
  unless (canonical.map (·.module_name)).Nodup do
    throw (IO.userError "Repeated canonical Declaration module")
  let baseline ← check_model compile_model canonical
  let initial ← match baseline with
    | .error (.manifest_rejected issue) => return ⟨.failed (.canonical_validation_failed issue) serving, []⟩
    | .error (.compiler_unavailable issue) => return ⟨.failed (.compiler_unavailable issue) serving, []⟩
    | .ok candidate => pure candidate
  if initial.canonical_hash != canonical_hash then
    return ⟨.failed .canonical_basis_changed serving, []⟩
  let counts := active.foldl (fun counts entry =>
    counts.insert entry.source.path ((counts[entry.source.path]?.getD 0) + 1))
    ({} : Std.HashMap String Nat)
  let unique := active.filter (fun entry => counts[entry.source.path]? == some 1)
  let layers := unique.foldl (fun layers entry => layers.insert entry.module_name .project)
    ({} : Std.HashMap Lean.Name ModelLayer)
  let layers := canonical.foldl (fun layers entry => layers.insert entry.module_name entry.layer) layers
  let mut pending := []
  let mut warnings := (active.filterMap fun entry =>
    if counts[entry.source.path]? == some 1 then none
    else some (manifest_diagnostic entry.source
      ⟨"Formal Declaration", .warning, "Ambiguous Project Declaration source path"⟩)).eraseDups.toArray
  for entry in unique.mergeSort (fun left right => left.source.path ≤ right.source.path) do
    if let some retained := canonical.find? (·.module_name == entry.module_name) then
      warnings := warnings.push ⟨entry.source, .duplicate_module entry.module_name retained.source⟩
    else
      match ← prepare_declaration layers entry with
      | .ok prepared => pending := prepared :: pending
      | .error issues => warnings := warnings ++ issues.toArray
  let basis := canonical.map fun manifest => ⟨manifest.source, manifest.module_name, [], none⟩
  let roster := unique.map fun entry => declaration_dependencies entry []
  let result ← apply_manifests basis roster pending.reverse (canonical, initial) fun (effective, _) _ manifest => do
    let next := effective ++ [manifest]
    match ← check_model compile_model next with
    | .error (.manifest_rejected issue) => return .rejected issue
    | .error (.compiler_unavailable issue) => return .stopped (.error (.compiler_unavailable issue))
    | .ok pin =>
      if pin.canonical_hash != canonical_hash then return .stopped (.ok pin)
      return .accepted (next, pin)
  let all_warnings := warnings.toList ++ result.skipped.map (fun (entry, issue) => admission_warning entry issue)
  return decide_project_model_build canonical_hash all_warnings
    (result.stopped.getD (.ok result.state.2))

end Anechoic.Model.Stage2
