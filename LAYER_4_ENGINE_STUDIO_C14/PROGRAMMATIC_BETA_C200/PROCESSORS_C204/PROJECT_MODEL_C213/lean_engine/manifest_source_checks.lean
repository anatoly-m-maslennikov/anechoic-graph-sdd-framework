import stage2_validation

namespace Anechoic.ManifestChecks

open Lean

structure BlockOrigin where
  manifest : System.FilePath
  template : String
  declaration_kind : Option String
  atom_module : String
  declared_imports : List String
  module_name : Name
  first_line : Nat
  last_line : Nat

def metamodel_sources : List (Name × System.FilePath) := [
  (`lean_edsl, "lean_edsl.lean"),
  (`anechoic_abstract_model, "anechoic_abstract_model.lean"),
  (`project_kinds, "project_kinds.lean"),
  (`anechoic_project_model, "anechoic_project_model.lean")]

private def import_policy : List (System.FilePath × List Name) := [
  ("lean_edsl.lean", [`Std.Time.Format, `Lean]),
  ("formal_statement_syntax.lean", [`Lean]),
  ("anechoic_abstract_model.lean", [`lean_edsl]),
  ("project_kinds.lean", [`anechoic_abstract_model]),
  ("anechoic_project_model.lean", [`project_kinds]),
  ("relation_catalog.lean", [`project_kinds]),
  ("model_manifests.lean", [`anechoic_project_model, `relation_catalog]),
  ("parent_relation_admission.lean", [`model_manifests]),
  ("stage2_model.lean", [`model_manifests]),
  ("stage2_validation.lean", [`stage2_model]),
  ("stage2_generated_checks.lean", [`stage2_validation]),
  ("stage2_manifest_admission.lean", [`stage2_validation]),
  ("stage2_admission_checks.lean", [`stage2_manifest_admission]),
  ("stage2_model_overlay.lean", [`stage2_manifest_admission]),
  ("stage2_overlay_checks.lean", [`stage2_model_overlay, `stage2_model_publication]),
  ("stage2_model_name_selection.lean", [`stage2_model_overlay]),
  ("stage2_name_selection_checks.lean", [`stage2_model_name_selection]),
  ("stage2_compiled_overlay_checks.lean", [`stage2_project_model_build]),
  ("stage2_model_publication.lean", [`stage2_manifest_admission]),
  ("stage2_project_model_build.lean", [`stage2_model_name_selection, `stage2_model_publication]),
  ("stage2_publication_checks.lean", [`stage2_model_publication]),
  ("manifest_source_checks.lean", [`stage2_validation]),
  ("model_tree.lean", [`entity_validation, `stage2_validation]),
  ("entity_validation.lean", [`parent_relation_admission]),
  ("atom_validation_fixtures.lean", [`model_ownership_checks]),
  ("entity_validation_checks.lean", [`atom_validation_fixtures]),
  ("atom_property_matrix_checks.lean", [`atom_validation_fixtures]),
  ("generated_validation_checks.lean", [`model_ownership_checks]),
  ("model_ownership_checks.lean", [`model_tree, `entity_validation, `manifest_source_checks, `formal_statement_syntax])
]

private def check_imports : IO Unit := do
  for (file, allowed) in import_policy do
    let source ← IO.FS.readFile file
    let (imports, _, messages) ← Elab.parseImports source (some file.toString)
    if messages.hasErrors then
      throw (IO.userError s!"{file}: invalid Lean import header")
    let init_imports : Array Import := #[{ module := `Init }, { module := `Init, isMeta := true }]
    let expected := init_imports ++ (allowed.map fun name => ({ module := name } : Import)).toArray
    unless imports == expected do
      let actual := String.intercalate ", " (imports.toList.drop 2 |>.map toString)
      throw (IO.userError s!"{file}: import policy requires {allowed}, found {actual}")

structure ManifestEvidence where
  template : String
  blocks : List Nat
  carrier : String
  family : Option String := none
  declaration_kind : Option String := none
  extra_imports : Option (List String) := none
  deriving FromJson

private def source_entry (catalog : Json) (name : String) : Except String ManifestEvidence := do
  let entry ← catalog.getObjVal? name
  if (entry.getObjVal? "proofs").isOk then
    throw "Manifest evidence cannot contain proof attachments"
  fromJson? entry

#guard
  let fields := [("template", toJson "property_manifest"), ("blocks", toJson [1]),
    ("carrier", toJson "../../01_draft/property.md")]
  let readEntry := fun fields => source_entry (Json.mkObj [("property.md", Json.mkObj fields)]) "property.md"
  (readEntry fields).isOk && !(readEntry (("proofs", toJson "#guard true") :: fields)).isOk

private def evidence_catalog (directory : System.FilePath) : IO Json := do
  let raw ← IO.FS.readFile (directory / "manifest-evidence.json")
  IO.ofExcept (Json.parse raw)

def manifest_evidence (file : System.FilePath) : IO ManifestEvidence := do
  let catalog ← evidence_catalog (file.parent.getD ".")
  IO.ofExcept (source_entry catalog (file.fileName.getD ""))

def manifest_code_and_imports (code : String) : String × List String :=
  let lines := code.splitOn "\n"
  let header := lines.takeWhile (·.startsWith "import ")
  (String.intercalate "\n" (lines.drop header.length),
    (header.filter (·.startsWith "import Anechoic.Atoms.")).map fun line =>
      (line.drop "import ".length).toString)

private def carrier_module (header : String) : Except String String := do
  let [id] := (header.splitOn "\n").filterMap fun line =>
    if line.startsWith "Atom ID: " then some (line.drop "Atom ID: ".length).toString else none
    | throw "Expected one Beta Atom ID"
  let ["AN", "S", ordinal] := id.splitOn "-"
    | throw s!"Invalid Spec Atom ID {id}"
  unless ordinal.toNat?.isSome do throw s!"Invalid Spec Atom ID {id}"
  return s!"Anechoic.Atoms.AN_S_{ordinal}"

private def formals (file : System.FilePath) (text : String)
    (evidence : ManifestEvidence) : IO (List String × List String) := do
  let family : Anechoic.Model.AtomFamily ← match evidence.family with
    | none | some "spec" => pure .spec
    | some "project_config" => pure .project_config
    | some family => throw (IO.userError s!"{file}: unknown Model Manifest family {family}")
  let some template := Anechoic.Model.Stage2.lookup_template family .model evidence.template
    | throw (IO.userError s!"{file}: unknown Model Manifest Template {evidence.template}")
  let issues := Anechoic.Model.Stage2.content_diagnostics template false
    Anechoic.Model.Stage2.canonical_revision_validation text
  unless issues.isEmpty do
    throw (IO.userError s!"{file}: {repr issues}")
  let code ← IO.ofExcept ((Anechoic.Model.Stage2.formal_lean_source text "Formal Manifest").mapError
    fun message => s!"{file}: {message}")
  let (code, imports) := manifest_code_and_imports code
  let mut remaining := code.toList
  let mut blocks := []
  for (length, index) in evidence.blocks.zipIdx do
    let chars := remaining.take length
    unless chars.length == length && chars.getLast? == some '\n' do
      throw (IO.userError s!"{file}: invalid formal source block boundary")
    blocks := String.ofList (chars.take (length - 1)) :: blocks
    remaining := remaining.drop length
    if index + 1 < evidence.blocks.length then
      unless remaining.head? == some '\n' do
        throw (IO.userError s!"{file}: missing formal source separator")
      remaining := remaining.drop 1
  unless remaining.isEmpty && !blocks.isEmpty do
    throw (IO.userError s!"{file}: formal source outside its bound blocks")
  return (blocks.reverse, imports)

private def locate_block (file : System.FilePath) (evidence : ManifestEvidence) (block : String)
    (atom_module : String) (declared_imports : List String)
    (modules : List (Name × String)) : IO BlockOrigin := do
  let mut locations := []
  for (module_name, source) in modules do
    match source.splitOn block with
    | [_] => pure ()
    | [before, after] =>
      if (before.isEmpty || before.endsWith "\n") && (after.isEmpty || after.startsWith "\n") then
        let first_line := (before.splitOn "\n").length
        let last_line := first_line + (block.splitOn "\n").length - 1
        let origin : BlockOrigin := {
          manifest := file
          template := evidence.template
          declaration_kind := evidence.declaration_kind
          atom_module, declared_imports
          module_name, first_line, last_line
        }
        locations := origin :: locations
    | _ => throw (IO.userError s!"{file}: its Lean block appears more than once in {module_name}.lean")
  let [origin] := locations
    | throw (IO.userError s!"{file}: expected its Lean block in exactly one compiled module")
  return origin

def manifest_origins : IO (Array BlockOrigin) := do
  let authored := [`model_manifests, `relation_catalog, `model_ownership_checks].map
    fun name => (name, System.FilePath.mk s!"{name}.lean")
  let modules ← (metamodel_sources ++ authored).mapM fun (name, path) => do
    let source ← IO.FS.readFile path
    return (name, source)
  let mut origins := #[]
  for directory in [("." : System.FilePath), "relations"] do
    let catalog ← evidence_catalog directory
    let files ← directory.readDir
    let entries ← IO.ofExcept catalog.getObj?
    for file in files.qsort (fun a b => a.path.toString < b.path.toString) do
      if file.path.extension == some "md" then
        let name := file.fileName
        let text ← IO.FS.readFile file.path
        let is_manifest := directory == "relations" || (catalog.getObjVal? name).isOk ||
          name.endsWith "-manifest.md" || name.endsWith "-manifests.md" ||
          Anechoic.Model.Stage2.has_formal_manifest_section text
        if is_manifest then
          throw (IO.userError s!"{file.path}: authored Manifests belong in Draft Atom carriers")
    for (name, _) in entries.toList do
      let key := directory / name
      let evidence ← IO.ofExcept (source_entry catalog name)
      let carrier := directory / evidence.carrier
      let text ← IO.FS.readFile carrier
      unless text.startsWith "---\n" do
        throw (IO.userError s!"{carrier}: missing Atom Header")
      let header :: body :: rest := text.splitOn "\n---\n"
        | throw (IO.userError s!"{carrier}: unclosed Atom Header")
      let atom_module ← IO.ofExcept (carrier_module header)
      let (declaration_blocks, imports) ← formals carrier (String.intercalate "\n---\n" (body :: rest)) evidence
      for block in declaration_blocks do
        let origin ← locate_block key evidence block atom_module imports modules
        if let some prior := origins.find? (fun current =>
            current.module_name == origin.module_name &&
            decide (current.first_line ≤ origin.last_line && origin.first_line ≤ current.last_line)) then
          throw (IO.userError s!"{carrier}: its Lean block shares compiled source with {prior.manifest}")
        origins := origins.push origin
  return origins

#guard Anechoic.Model.Stage2.has_formal_manifest_section "## Formal Manifest\n"
#guard !Anechoic.Model.Stage2.has_formal_manifest_section "~~~markdown\n## Formal Manifest\n~~~"
#guard !Anechoic.Model.Stage2.has_formal_manifest_section "### Formal Manifest"

run_cmd do
  check_imports
  let origins ← manifest_origins
  let manifests := origins.foldl (fun paths origin =>
    if paths.contains origin.manifest then paths else paths.push origin.manifest) (#[] : Array System.FilePath)
  logInfo m!"PASS imports and {origins.size} Formal Manifest blocks across {manifests.size} Manifests"

end Anechoic.ManifestChecks
