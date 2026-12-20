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

private def columns (extended : Bool) : Except String (List Schema.Column) := do
  let (entities, sections) ← compiled_shapes extended
  Schema.columns entities (sections.flatMap ProjectionTemplate.column_headings)

private def verified_sql : Except String Json := do
  let canonical_columns ← columns false
  let extended_columns ← columns true
  let canonical := Schema.create_table canonical_columns
  let extended := Schema.create_table extended_columns
  let scope : Anechoic.Programmatic.RuntimeScope := ⟨"project", "runtime", "instance"⟩
  let receipt : StagingReceipt := ⟨scope, .anechoic, "watcher", "next", some "earlier", ["atoms"],
    [.renamed "atoms/old.md" "atoms/new.md", .removed "atoms/deleted.md"], [], .continuous, none, none, none⟩
  let previous : Anechoic.Programmatic.Endpoint.AtomProjectionCommit :=
    ⟨⟨scope, "job", "earlier", "manifest", "canonical", none⟩, .atomProjection, "published"⟩
  let installed : InstalledProjection := ⟨some previous, canonical⟩
  let initial ← projection_mode canonical "canonical" receipt none
  let delta ← projection_mode canonical "canonical" receipt (some installed)
  let changed_model ← projection_mode canonical "new-model" receipt (some installed)
  let changed_columns ← projection_mode extended "extended" receipt (some installed)
  let missing_receipt ← projection_mode canonical "canonical" receipt (some { installed with publication := none })
  let stage_gap ← projection_mode canonical "canonical" { receipt with previousGeneration := some "skipped" } (some installed)
  let paths := ["atoms/old.md", "atoms/new.md", "atoms/deleted.md"]
  unless initial == .install && delta == .affected paths && changed_model == .reconcile &&
      changed_columns == .replace_schema && missing_receipt == .reconcile && stage_gap == .reconcile &&
      !(projection_mode extended "canonical" receipt (some installed)).isOk &&
      !(projection_mode canonical "canonical" { receipt with scope := { scope with project := "foreign" } }
        (some installed)).isOk do
    throw "Projection mode failed to preserve continuity, scope, or physical layout"
  let program : ProjectionSqlProgram :=
    ⟨"canonical", "stage-commit", delta, "published", ⟨"fixture prep", []⟩, []⟩
  let retained : RetainedStage := ⟨"load-attempt", receipt.generation, "stage-commit"⟩
  let statements ← projection_statements canonical_columns "canonical" retained delta program
  let rebuilt ← projection_statements extended_columns "extended" retained changed_columns
    { program with model_basis := "extended", mode := changed_columns }
  unless statements.all (fun statement => !(statement.sql.startsWith "DROP VIEW atom_processor.mrt_current_hashes") &&
      !(statement.sql.startsWith "DROP TABLE atom_processor.mrt_atoms") &&
      !(statement.sql.startsWith "CREATE TABLE atom_processor.mrt_atoms")) &&
      statements[1]?.any (fun step => step.sql.startsWith "CREATE TEMP TABLE c217_staging_pin" &&
        step.parameters == [toJson retained.attempt_id, toJson retained.generation]) &&
      statements[2]?.any (·.sql.startsWith "CREATE TEMP VIEW c217_staged_atoms") &&
      statements[3]?.any (·.sql.startsWith "CREATE TEMP TABLE c217_template_bindings") &&
      statements[4]?.any (·.sql == normalized_staged_atoms.sql) &&
      ((statements.dropWhile (·.sql != "fixture prep")).take 3 |>.map (·.sql)) ==
        ["fixture prep", (check_projection_coverage delta).sql, publish_rows_and_rejections.sql] &&
      statements.any (·.sql == "DROP VIEW temp.main.c217_normalized_atoms;") &&
      rebuilt[3]?.any (·.sql == "DROP VIEW atom_processor.mrt_current_hashes;") &&
      rebuilt.any (·.sql == extended) &&
      !(projection_statements canonical_columns "canonical" { retained with commit_id := "other-commit" } delta program).isOk do
    throw "Projection transaction misordered its guard or physical layout changes"
  return Json.mkObj [("canonical_ddl", toJson canonical), ("extended_ddl", toJson extended),
    ("canonical_int_rows_ddl", toJson (Schema.create_projection_rows canonical_columns)),
    ("extended_int_rows_ddl", toJson (Schema.create_projection_rows extended_columns)),
    ("int_attempts_ddl", toJson create_projection_attempts.sql),
    ("publish", toJson publish_rows_and_rejections.sql)]

def main : IO Unit := do
  IO.println (← IO.ofExcept verified_sql).compress
