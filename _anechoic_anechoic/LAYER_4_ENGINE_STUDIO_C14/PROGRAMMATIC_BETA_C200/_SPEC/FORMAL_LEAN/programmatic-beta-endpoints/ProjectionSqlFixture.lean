import AtomProjectionCommands
import atom_validation_fixtures

open Anechoic.AtomPublication Anechoic.Model Anechoic.ManifestChecks
open Anechoic.LocalDatabase (SqlStatement)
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

private def commands (extended : Bool) : Except String (List SqlStatement) := do
  let (entities, sections) ← compiled_shapes extended
  let rows := projected extended
  let atoms ← rows.published_atoms.mapM fun atom => do
    let content ← normalize_sections sections atom.header atom.content
    return { atom with content }
  projection_statements (if extended then "extended" else "canonical") entities sections { rows with published_atoms := atoms }

def main : IO Unit := do
  let actions ← IO.ofExcept ([false, true].mapM commands)
  IO.println (toJson (actions.map fun statements =>
    statements.map fun statement => Json.mkObj [("sql", toJson statement.sql),
      ("parameters", toJson statement.parameters)])).compress
