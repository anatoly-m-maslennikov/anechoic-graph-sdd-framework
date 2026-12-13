import stage2_validation

namespace Anechoic.ManifestChecks

open Lean

structure BlockOrigin where
  manifest : System.FilePath
  template : String
  declaration_kind : Option String
  module_import : String
  declared_imports : List String
  module_name : Name
  group_name : Name

def metamodel_sources : List (Name × System.FilePath) := [
  (`lean_edsl, "lean_edsl.lean"),
  (`anechoic_abstract_model, "anechoic_abstract_model.lean"),
  (`project_kinds, "project_kinds.lean"),
  (`anechoic_project_model, "anechoic_project_model.lean")]

private def import_policy : List (System.FilePath × List Name) := [
  ("lean_edsl.lean", [`Lean]),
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
  ("model_compiler_contract.lean", [`stage2_model_publication]),
  ("model_compiler_binding_checks.lean", [`model_compiler_contract, `stage2_project_model_build]),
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
  let assemblies ← IO.ofExcept (Json.parse (← IO.FS.readFile "engine-imports.json"))
  for (file, allowed) in import_policy do
    let source ← IO.FS.readFile file
    let (imports, _, messages) ← Elab.parseImports source (some file.toString)
    if messages.hasErrors then
      throw (IO.userError s!"{file}: invalid Lean import header")
    let init_imports : Array Import := #[{ module := `Init }, { module := `Init, isMeta := true }]
    let stem := (file.fileName.getD "").dropEnd ".lean".length |>.toString
    let native := (assemblies.getObjValAs? (List String) stem).toOption.getD []
    let approved := native.map String.toName ++ allowed
    let expected := init_imports ++ (approved.map fun name => ({ module := name } : Import)).toArray
    unless imports == expected do
      let actual := String.intercalate ", " (imports.toList.drop 2 |>.map toString)
      throw (IO.userError s!"{file}: import policy requires {approved}, found {actual}")

structure ManifestEvidence where
  template : String
  carrier : String
  family : Option String := none
  declaration_kind : Option String := none
  extra_imports : Option (List String) := none
  module : Option String := none
  source_file : Option String := none
  group : Option String := none
  deriving FromJson

private def source_entry (catalog : Json) (name : String) : Except String ManifestEvidence := do
  let entry ← catalog.getObjVal? name
  if (entry.getObjVal? "proofs").isOk then
    throw "Manifest evidence cannot contain proof attachments"
  fromJson? entry

#guard
  let fields := [("template", toJson "property_manifest"),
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
    (header.filter (·.startsWith "import LAYER_")).map fun line =>
      (line.drop "import ".length).toString)

private def formals (file : System.FilePath) (text : String)
    (evidence : ManifestEvidence) : IO String := do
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
  IO.ofExcept ((Anechoic.Model.Stage2.formal_lean_source text "Formal Manifest").mapError
    fun message => s!"{file}: {message}")

def manifest_origins : IO (Array BlockOrigin) := do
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
      let _ :: body :: rest := text.splitOn "\n---\n"
        | throw (IO.userError s!"{carrier}: unclosed Atom Header")
      let some module_import := evidence.module
        | throw (IO.userError s!"{carrier}: missing extracted Manifest module name")
      let some source_file := evidence.source_file
        | throw (IO.userError s!"{carrier}: missing extracted Manifest path")
      let source ← IO.FS.readFile source_file
      let source_code ← formals carrier (String.intercalate "\n---\n" (body :: rest)) evidence
      unless source == source_code do
        throw (IO.userError s!"{carrier}: extracted module differs from the Formal Manifest")
      let some group := evidence.group
        | throw (IO.userError s!"{carrier}: missing engine import classification")
      if origins.any (·.module_import == module_import) then
        throw (IO.userError s!"{carrier}: multiple sources for {module_import}")
      origins := origins.push {
        manifest := key
        template := evidence.template
        declaration_kind := evidence.declaration_kind
        module_import
        module_name := module_import.toName
        group_name := group.toName
        declared_imports := (manifest_code_and_imports source).2
      }
  return origins

#guard Anechoic.Model.Stage2.has_formal_manifest_section "## Formal Manifest\n"
#guard !Anechoic.Model.Stage2.has_formal_manifest_section "~~~markdown\n## Formal Manifest\n~~~"
#guard !Anechoic.Model.Stage2.has_formal_manifest_section "### Formal Manifest"

run_cmd do
  check_imports
  let origins ← manifest_origins
  logInfo m!"PASS imports and verbatim sources for {origins.size} Formal Manifests"

end Anechoic.ManifestChecks
