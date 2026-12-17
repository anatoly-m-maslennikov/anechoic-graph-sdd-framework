import AtomProjectionCommands
import atom_validation_fixtures

open Anechoic.AtomPublication Anechoic.Model Anechoic.ManifestChecks
open Anechoic.LocalDatabase (SqlStatement)
open Anechoic.Programmatic (StagingReceipt)
open Lean (Json toJson)

private def extension_template : AtomTemplate :=
  { decision_template with
    name := "Review Memo"
    token := "REVIEW_MEMO"
    aliases := []
    default := false
    sections := ["Reviewer note"] }

private def compiled_shapes (extended : Bool) : Except String (List CompiledEntity × List ProjectionTemplate) := do
  let additions := if extended then [extension_template] else []
  let parents ← if additions.isEmpty then .ok compiled_atom_parents
    else validate_project_template_additions compiled_atom_parents compiled_project_config_templates additions
  let effective := compiled_project_config_templates ++ additions
  let kinds := (spec_templates ++ ticket_templates ++ effective).map (·.ref)
  let entities ← kinds.mapM fun kind => validate_model_entity {
    kind, parents, properties := compiled_atom_properties, model_config_templates := effective }
  let templates := Stage2.template_catalog ++ effective.map Stage2.project_template_view
  return (entities, templates.map ProjectionTemplate.from_resolved)

private def projected (extended : Bool) : ProjectionRows :=
  let relations := Json.mkObj [("IS_CONTAINED_BY", .str "C217")]
  let content := Json.mkObj ([("Summary", .str "Projection fixture"),
    ("Component Identity", .str "declared identity"), ("Component Contract", .str "declared contract")] ++
    (if extended then [("Reviewer note", .str "Visible only with the extension")] else []))
  let atoms : List PublishedAtom := [1, 2, 3].map fun version =>
    let header := Json.mkObj [
      ("Identity", .mkObj [("ID", .str "AN-S-123"), ("Role", .str "Specification")]),
      ("Revision", .mkObj [("version", toJson version), ("status", .str (if version == 2 then "active" else "draft"))]),
      ("Directive", .mkObj [("Template", .str "component_manifest")]),
      ("Relations", relations)]
    ⟨"AN-S-123", version, "fixture.md", s!"atoms/fixture-{version}.md", header, content,
      .mkObj [("blocks", .arr #[.str "AN-T-4514"])], []⟩
  let parsed : List ParsedAtom := atoms.map fun atom =>
    ⟨atom.id, atom.version, atom.path,
      .mkObj [("formal_claim", .str (if extended then "new claim" else "first claim"))], relations⟩
  ⟨"projection", parsed, [⟨"atoms/broken.md", none, none, "invalid", "Invalid Atom"⟩], atoms⟩

private def normalized_projection (sections : List ProjectionTemplate) (rows : ProjectionRows) :
    Except String ProjectionRows := do
  let atoms ← rows.published_atoms.mapM fun atom => do
    let content ← normalize_sections sections atom.header atom.content
    return { atom with content }
  return { rows with published_atoms := atoms }

private def commands (extended : Bool) : Except String (List SqlStatement) := do
  let (entities, sections) ← compiled_shapes extended
  let rows ← normalized_projection sections (projected extended)
  projection_statements (if extended then "extended" else "canonical") entities sections rows none

private def delta_commands : Except String (List (List SqlStatement)) := do
  let (entities, sections) ← compiled_shapes false
  let canonical ← normalized_projection sections (projected false)
  let [_, moving, neighbor] := canonical.published_atoms | throw "Expected three initial Atoms"
  let untouched := { neighbor with
    id := "AN-S-999"
    name := "untouched.md"
    path := "atoms/untouched.md"
    header := neighbor.header.setObjVal! "Identity"
      (.mkObj [("ID", .str "AN-S-999"), ("Role", .str "Specification")]) }
  let unchanged : ParsedAtom := ⟨untouched.id, untouched.version, untouched.path, .mkObj [],
    (untouched.header.getObjVal? "Relations").toOption.getD .null⟩
  let initial := { canonical with
    published_atoms := canonical.published_atoms ++ [untouched]
    parsed_atoms := canonical.parsed_atoms ++ [unchanged] }
  let columns ← Schema.columns entities (sections.flatMap ProjectionTemplate.column_headings)
  let path_rows ← publication_paths columns initial
  let scope : Anechoic.Programmatic.RuntimeScope := ⟨"project", "runtime", "instance"⟩
  let installed : InstalledProjection :=
    ⟨some ⟨⟨scope, "prior-job", "staged", "manifest", "canonical", none⟩, .atomProjection, "prior-data"⟩,
      Schema.create_table columns, path_rows.toList.map Prod.snd⟩
  let header := Lean.Json.mkObj [
    ("Identity", .mkObj [("ID", .str "AN-S-100"), ("Role", .str "Specification")]),
    ("Revision", .mkObj [("version", toJson (4 : Nat)), ("status", .str "draft")]),
    ("Directive", .mkObj [("Template", .str "component_manifest")]),
    ("Relations", .mkObj [("IS_CONTAINED_BY", .str "C211")])]
  let replacements := [
    { moving with name := "renamed.md", path := "atoms/renamed.md" },
    { neighbor with relations := .mkObj [("blocks", .arr #[.str "AN-T-4513"])] },
    { moving with id := "AN-S-100", version := 4, name := "added.md", path := "atoms/added.md", header }]
  let after : ProjectionRows := { initial with
    published_atoms := replacements
    parsed_atoms := replacements.map fun atom => ⟨atom.id, atom.version, atom.path, .mkObj [],
      (atom.header.getObjVal? "Relations").toOption.getD .null⟩ }
  let staging : StagingReceipt := ⟨scope, .anechoic, "watcher", "later", some "staged",
    ["atoms"], [.removed "atoms/fixture-1.md", .renamed moving.path "atoms/renamed.md", .created "atoms/added.md"],
    [], .continuous, none, none, none⟩
  let paths := ["atoms/broken.md", "atoms/fixture-1.md", moving.path, neighbor.path, "atoms/renamed.md", "atoms/added.md"]
  let retained := { installed with paths := installed.paths.filter (fun rows => paths.contains rows.path) }
  let definition := Schema.create_table columns
  let coverage := fun selected basis receipt before =>
    covers_projection_input selected definition basis receipt (some before) (replacements.map (·.path))
  unless coverage (.affected paths) "canonical" staging retained &&
      !coverage (.affected paths) "canonical" staging installed &&
      !coverage (.affected ["atoms/renamed.md", "atoms/added.md"]) "canonical" staging retained &&
      !coverage .complete "canonical" staging installed &&
      !coverage .complete "canonical" { staging with previousGeneration := none }
        { installed with table_definition := "different" } &&
      !coverage (.affected paths) "updated-model" staging retained &&
      coverage .complete "updated-model" staging installed &&
      coverage .complete "canonical" staging { installed with publication := none } &&
      !coverage (.affected paths) "canonical" staging { retained with publication := none } &&
      !coverage (.affected paths) "canonical" { staging with scope := { scope with project := "foreign" } } retained &&
      coverage .complete "canonical" { staging with previousGeneration := some "coalesced" } installed do
    throw "Projection input coverage accepted a missing change or an unproved continuity"
  let baseline ← projection_statements "canonical" entities sections initial none
  let delta ← projection_statements "canonical" entities sections after (some retained)
  let same_layout ← projection_statements "updated-model" entities sections initial (some installed)
  let (extended_entities, extended_sections) ← compiled_shapes true
  let extended ← normalized_projection extended_sections (projected true)
  let changed_layout ← projection_statements "extended" extended_entities extended_sections extended (some installed)
  let fresh ← projection_statements "canonical" entities sections
    { after with published_atoms := after.published_atoms ++ [untouched], parsed_atoms := after.parsed_atoms ++ [unchanged] } none
  unless delta.length > 1 && same_layout.length == 1 &&
      delta.all (fun statement => !(statement.sql.startsWith "DROP") && !(statement.sql.startsWith "CREATE")) &&
      changed_layout.any (fun statement => statement.sql.startsWith "DROP TABLE") &&
      !(projection_statements "canonical" entities sections initial
        (some { installed with table_definition := "different" })).isOk do
    throw "Projection chose the wrong physical publication plan"
  return [baseline, delta, same_layout, changed_layout, fresh]

def main (args : List String) : IO Unit := do
  let delta ← IO.ofExcept delta_commands
  let actions ← if args == ["--delta"] then pure delta else IO.ofExcept ([false, true].mapM commands)
  IO.println (toJson (actions.map fun statements =>
    statements.map fun statement => Json.mkObj [("sql", toJson statement.sql),
      ("parameters", toJson statement.parameters)])).compress
