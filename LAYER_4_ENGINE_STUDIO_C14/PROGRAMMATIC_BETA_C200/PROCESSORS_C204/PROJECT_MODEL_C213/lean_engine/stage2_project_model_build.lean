import stage2_model_publication

namespace Anechoic.Model.Stage2

inductive ModelLayer where
  | edsl | abstract | project

structure ModelContribution where
  source : ManifestSource
  module_name : Lean.Name
  layer : ModelLayer
  code : String

structure ActiveModelManifest where
  source : ManifestSource
  module_name : Lean.Name
  family : AtomFamily
  template_id : String
  viewpoint : Option String
  header_valid : Bool
  body : String
  project_parent : Option ManifestSource := none

private structure PreparedManifest where
  contribution : ModelContribution
  imports : List Lean.Name
  project_parent : Option ManifestSource

private def standard_module (name : Lean.Name) : Bool :=
  [`Init, `Lean, `Std].contains name.getRoot

private def project_import_admitted : ModelLayer → ModelLayer → Bool
  | .abstract, .abstract | .project, .abstract | .project, .project => true
  | _, _ => false

private def prepare_manifest (layers : Std.HashMap Lean.Name ModelLayer) (entry : ActiveModelManifest) :
    IO (Except (List ManifestWarning) PreparedManifest) := do
  let issues := build_diagnostics entry.family .model entry.template_id entry.viewpoint entry.header_valid entry.body
  if !issues.isEmpty then return .error (issues.map (manifest_diagnostic entry.source))
  match formal_lean_source entry.body "Formal Manifest" with
  | .error issue =>
    return .error [manifest_diagnostic entry.source ⟨"Formal Manifest", .error, issue⟩]
  | .ok code =>
    let (header, _, messages) ← Lean.Parser.parseHeader (Lean.Parser.mkInputContext code entry.source.path)
    if messages.hasErrors then
      let rendered ← messages.toList.mapM (m := BaseIO) Lean.Message.toString
      let diagnostic := String.intercalate "\n" rendered
      return .error [manifest_diagnostic entry.source ⟨"Formal Manifest", .error, diagnostic⟩]
    let imports := (Lean.Elab.headerToImports header (includeInit := false)).toList.map (·.module)
    if standard_module entry.module_name then
      return .error [manifest_diagnostic entry.source
        ⟨"Formal Manifest", .error, s!"Reserved Lean standard module {entry.module_name}"⟩]
    if !(decide imports.Nodup) then
      return .error [manifest_diagnostic entry.source ⟨"Formal Manifest", .error, "Duplicate Manifest import"⟩]
    let layer := layers[entry.module_name]?.getD .project
    if let some target := imports.find? (fun name =>
        standard_module name || !(layers[name]?.any (project_import_admitted layer))) then
      return .error [manifest_diagnostic entry.source
        ⟨"Formal Manifest", .error, s!"Import {target} is outside the admitted Model layer dependencies"⟩]
    return .ok ⟨⟨entry.source, entry.module_name, layer, code⟩, imports, entry.project_parent⟩

private def waiting_on (entry : PreparedManifest) (pending accepted : List ModelContribution) :
    List ManifestSource :=
  pending.filterMap fun provider =>
    if entry.project_parent == some provider.source ||
        (entry.imports.contains provider.module_name &&
          !accepted.any (·.module_name == provider.module_name)) then
      some provider.source
    else none

private def unavailable_dependency (entry : PreparedManifest)
    (roster : List ActiveModelManifest) (effective : List ModelContribution) : Option ManifestSource :=
  let missing_parent := entry.project_parent.filter fun parent => !effective.any (·.source == parent)
  missing_parent.orElse fun _ => roster.findSome? fun provider =>
    if entry.imports.contains provider.module_name &&
        !effective.any (·.module_name == provider.module_name) then
      some provider.source
    else none

private def check_model (compile_model : List ModelContribution → IO (Except ModelCompileError ProjectModelPin))
    (model : List ModelContribution) : IO (Except ModelCompileError ProjectModelPin) := do
  try compile_model model
  catch error => return .error (.compiler_unavailable error.toString)

-- The compiler checks the candidate with the effective Model and returns its content pin.
-- The canonical base is validated before any Project extension is attempted.
def build_stage2_project_model (canonical_hash : String) (published : Option ProjectModelPin)
    (canonical : List ModelContribution) (active : List ActiveModelManifest)
    (compile_model : List ModelContribution → IO (Except ModelCompileError ProjectModelPin)) :
    IO ProjectModelBuildDecision := do
  unless (active.map (·.source.path)).Nodup do
    throw (IO.userError "Repeated Project-relative Manifest path")
  unless (canonical.map (·.module_name)).Nodup do
    throw (IO.userError "Repeated canonical Manifest module")
  let baseline ← check_model compile_model canonical
  let .ok initial := baseline
    | return decide_project_model_build canonical_hash published false [] baseline
  let mut candidate := initial
  if candidate.canonical_hash != canonical_hash then
    return decide_project_model_build canonical_hash published false [] baseline

  let layers := active.foldl (fun layers entry => layers.insert entry.module_name .project)
    ({} : Std.HashMap Lean.Name ModelLayer)
  let layers := canonical.foldl (fun layers entry => layers.insert entry.module_name entry.layer) layers
  let mut pending : List PreparedManifest := []
  let mut warnings := #[]
  for entry in active.mergeSort (fun left right => left.source.path ≤ right.source.path) do
    match ← prepare_manifest layers entry with
    | .ok prepared => pending := prepared :: pending
    | .error issues => warnings := warnings ++ issues.toArray
  pending := pending.reverse
  let mut effective := canonical
  let mut accepted : List ModelContribution := []
  for _ in [:pending.length] do
    if pending.isEmpty then break
    let unfinished := pending.map (·.contribution)
    let some entry := pending.find? (fun entry =>
        accepted.any (·.module_name == entry.contribution.module_name) ||
          (waiting_on entry unfinished accepted).isEmpty) | do
      for blocked in pending do
        warnings := warnings.push ⟨blocked.contribution.source, .dependency_cycle (waiting_on blocked unfinished accepted)⟩
      break
    let manifest := entry.contribution
    pending := pending.filter (·.contribution.source != manifest.source)
    if let some winner := accepted.find? (·.module_name == manifest.module_name) then
      warnings := warnings.push ⟨manifest.source, .duplicate_module manifest.module_name winner.source⟩
    else if let some dependency := unavailable_dependency entry active effective then
      warnings := warnings.push ⟨manifest.source, .unavailable_dependency dependency⟩
    else
      let next := effective.filter (·.module_name != manifest.module_name) ++ [manifest]
      match ← check_model compile_model next with
      | .error (.manifest_rejected issue) =>
        warnings := warnings.push (manifest_diagnostic manifest.source ⟨"Formal Manifest", .error, issue⟩)
      | .error (.compiler_unavailable issue) =>
        return decide_project_model_build canonical_hash published false warnings.toList
          (.error (.compiler_unavailable issue))
      | .ok pin =>
        if pin.canonical_hash != canonical_hash then
          return decide_project_model_build canonical_hash published false warnings.toList (.ok pin)
        effective := next
        accepted := manifest :: accepted
        candidate := pin
  return decide_project_model_build canonical_hash published (!active.isEmpty && accepted.isEmpty)
    warnings.toList (.ok candidate)

end Anechoic.Model.Stage2
