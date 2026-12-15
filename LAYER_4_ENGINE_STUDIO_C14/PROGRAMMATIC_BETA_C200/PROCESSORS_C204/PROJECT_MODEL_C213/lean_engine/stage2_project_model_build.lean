import stage2_model_publication

namespace Anechoic.Model.Stage2

inductive ModelLayer where
  | edsl | abstract | project

structure ModelContribution where
  source : ManifestSource
  module_name : Lean.Name
  layer : ModelLayer
  code : String
  project_config : Bool := false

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

private def project_import_admitted : ModelLayer → Bool
  | .abstract | .project => true
  | .edsl => false

private partial def template_data : Lean.Syntax → Bool
  | .atom .. | .ident .. => true
  | .node _ kind args =>
    [`null, `str, `num, `fieldIdx, `«term[_]», `Lean.Parser.Term.dotIdent,
      `Lean.Parser.Term.proj, `Lean.Parser.Term.anonymousCtor, `Lean.Parser.Term.paren,
      `Lean.Parser.Term.structInstFields, `Lean.Parser.Term.structInstField,
      `Lean.Parser.Term.structInstLVal, `Lean.Parser.Term.structInstFieldDef].contains kind &&
      args.all template_data
  | .missing => false

private def project_template_syntax (env : Lean.Environment) (input : Lean.Parser.InputContext)
    (body : Lean.Parser.ModuleParserState) : Except String Unit := do
  let mut state := body
  let mut found := false
  repeat
    let (command, next, diagnostics) := Lean.Parser.parseCommand input { env, options := {} } state {}
    if diagnostics.hasErrors then throw "Invalid Lean in the Project Template declaration"
    if command.isOfKind `Lean.Parser.Command.eoi then break
    state := next
    if command.isOfKind `Lean.Parser.Command.open ||
        command.isOfKind `Lean.Parser.Command.namespace ||
        command.isOfKind `Lean.Parser.Command.end then
      continue
    let definition := command[1]
    let signature := definition[2]
    let annotation := signature[1][0][1]
    let value := definition[3]
    unless !found && command.isOfKind `Lean.Parser.Command.declaration &&
        (command[0].getArgs.all (·.getNumArgs == 0)) &&
        definition.isOfKind `Lean.Parser.Command.definition && signature[0].getNumArgs == 0 &&
        annotation.isIdent && [`AtomTemplate, `Anechoic.Model.AtomTemplate].contains annotation.getId &&
        value.isOfKind `Lean.Parser.Command.whereStructInst && value[2].getNumArgs == 0 &&
        definition[4].getNumArgs == 0 do
      throw "Project Config can add one AtomTemplate definition per Manifest in MVP"
    unless template_data value[1] do
      throw "Project Template fields must use data values or declared references"
    found := true
  unless found do throw "Project Config Manifest must declare an additional AtomTemplate"

private def prepare_manifest (env : Lean.Environment)
    (layers : Std.HashMap Lean.Name ModelLayer) (entry : ActiveModelManifest) :
    IO (Except (List ManifestWarning) PreparedManifest) := do
  let issues := build_diagnostics entry.family .model entry.template_id entry.viewpoint entry.header_valid entry.body
  if !issues.isEmpty then return .error (issues.map (manifest_diagnostic entry.source))
  let template := lookup_template entry.family .model entry.template_id
  if entry.family != .project_config || !template.any (·.address == model_manifest_parent.source) then
    return .error [manifest_diagnostic entry.source
      ⟨"Formal Manifest", .error, "Project Config can add only Templates in MVP"⟩]
  match formal_lean_source entry.body "Formal Manifest" with
  | .error issue =>
    return .error [manifest_diagnostic entry.source ⟨"Formal Manifest", .error, issue⟩]
  | .ok code =>
    let input := Lean.Parser.mkInputContext code entry.source.path
    let (header, body, messages) ← Lean.Parser.parseHeader input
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
    if let some target := imports.find? (fun name =>
        standard_module name || !(layers[name]?.any project_import_admitted)) then
      return .error [manifest_diagnostic entry.source
        ⟨"Formal Manifest", .error, s!"Import {target} is outside the admitted Model layer dependencies"⟩]
    if let .error issue := project_template_syntax env input body then
      return .error [manifest_diagnostic entry.source ⟨"Formal Manifest", .error, issue⟩]
    return .ok ⟨⟨entry.source, entry.module_name, .project, code, true⟩, imports, entry.project_parent⟩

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

-- The compiler checks the elaborated Project Templates against the effective Model before returning its pin.
-- The canonical base is validated before any Project extension is attempted.
def build_stage2_project_model (parser_env : Lean.Environment)
    (canonical_hash : String) (published : Option ProjectModelPin)
    (canonical : List ModelContribution) (active : List ActiveModelManifest)
    (compile_model : List ModelContribution → IO (Except ModelCompileError ProjectModelPin)) :
    IO ProjectModelBuildDecision := do
  unless (canonical.map (·.module_name)).Nodup do
    throw (IO.userError "Repeated canonical Manifest module")
  let baseline ← check_model compile_model canonical
  let serving := (select_startup_model canonical_hash published).serving
  let initial ← match baseline with
    | .error (.manifest_rejected issue) => return ⟨.failed (.canonical_validation_failed issue) serving, []⟩
    | .error (.compiler_unavailable issue) => return ⟨.failed (.compiler_unavailable issue) serving, []⟩
    | .ok candidate => pure candidate
  if initial.canonical_hash != canonical_hash then
    return ⟨.failed .canonical_basis_changed serving, []⟩
  let paths := active.map (·.source.path)
  if let some path := paths.find? (fun path => paths.count path > 1) then
    return ⟨.failed (.repeated_project_manifest_path path) (.canonical canonical_hash), []⟩
  if active.isEmpty then return decide_project_model_build canonical_hash published false [] baseline
  let mut candidate := initial

  let layers := active.foldl (fun layers entry => layers.insert entry.module_name .project)
    ({} : Std.HashMap Lean.Name ModelLayer)
  let layers := canonical.foldl (fun layers entry => layers.insert entry.module_name entry.layer) layers
  let mut pending : List PreparedManifest := []
  let mut warnings := #[]
  for entry in active.mergeSort (fun left right => left.source.path ≤ right.source.path) do
    if let some retained := canonical.find? (·.module_name == entry.module_name) then
      warnings := warnings.push ⟨entry.source, .duplicate_module entry.module_name retained.source⟩
    else
      match ← prepare_manifest parser_env layers entry with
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
      let next := effective ++ [manifest]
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
