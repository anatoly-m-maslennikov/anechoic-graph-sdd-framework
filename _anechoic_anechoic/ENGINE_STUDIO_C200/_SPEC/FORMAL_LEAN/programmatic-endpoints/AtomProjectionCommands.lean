import AtomProjection
import AnechoicStageSql
import AtomSectionProjection
import CurrentFormalHashesDDL
import LocalDatabase

namespace Anechoic.AtomPublication

open Anechoic.LocalDatabase (SqlStatement)
open Anechoic.Programmatic (ChangeEffect StagingReceipt)
open Anechoic.Programmatic.Endpoint (AtomProjectionCommit acceptsAtomProjectionCommit)
open Lean (Json toJson)

/-- The reader returns catalog metadata and the last confirmed publication. -/
structure InstalledProjection where
  publication : Option AtomProjectionCommit
  table_definition : String

inductive ProjectionMode where
  | install
  | affected (paths : List String)
  | reconcile
  | replace_schema
  deriving DecidableEq, Repr

def projection_mode (definition model_basis : String) (staging : StagingReceipt)
    (installed : Option InstalledProjection) : Except String ProjectionMode := do
  let some prior := installed | return .install
  if let some receipt := prior.publication then
    unless acceptsAtomProjectionCommit receipt.request receipt && receipt.request.scope == staging.scope &&
        !receipt.request.model.isEmpty && !receipt.request.anechoicGeneration.isEmpty do
      throw "Invalid prior Atom publication receipt"
    if receipt.request.model == model_basis then
      unless prior.table_definition == definition do
        throw "The installed definition disagrees with the published Model basis"
      if some receipt.request.anechoicGeneration == staging.previousGeneration then
        return .affected ((staging.effects.flatMap ChangeEffect.paths).eraseDups)
  return if prior.table_definition == definition then .reconcile else .replace_schema

/-- The owner compiler lowers the complete applicable Model and resolved Templates.
    Preparation reads temp.main.c217_normalized_atoms, records section errors per path, evaluates the remaining
    Model rules, derives the graph, writes owned INT rows,
    deletes superseded MRT keys, and materializes the connection-local publication inputs.
    Every candidate path has one recorded attempt. Unchanged results carry their computed row.
    An unavailable rule lowering is a compile failure before the transaction. -/
structure ProjectionSqlProgram where
  model_basis : String
  staging_commit_id : String
  mode : ProjectionMode
  generation : String
  prepare : SqlStatement
  rest : List SqlStatement

structure ProjectedAtom where
  path : String
  columns : List (String × Json)
  deriving BEq

structure ProjectionIssue where
  path : String
  code : String
  message : String
  deriving BEq

structure ProjectionObservation where
  request : Anechoic.Programmatic.Endpoint.AtomProjectionRequest
  staging_commit_id : String
  rows : List ProjectedAtom
  issues : List ProjectionIssue
  deriving BEq

private def order_observation (observation : ProjectionObservation) : ProjectionObservation :=
  { observation with
    rows := (observation.rows.map fun row =>
      { row with columns := row.columns.mergeSort (fun a b => a.1 ≤ b.1) }).mergeSort (fun a b => a.path ≤ b.path)
    issues := observation.issues.mergeSort (fun a b => if a.path != b.path then a.path ≤ b.path else if a.code != b.code then a.code ≤ b.code else a.message ≤ b.message) }

def agrees_with_model (reference duckdb : ProjectionObservation) : Bool :=
  !reference.staging_commit_id.isEmpty &&
  order_observation reference == order_observation duckdb

private def require_model_basis (basis : String) : SqlStatement :=
  ⟨"SELECT CASE WHEN (SELECT count(*) FROM canon.mrt_model) = 1 " ++
    "AND EXISTS (SELECT 1 FROM canon.mrt_model WHERE basis = ?) " ++
    "AND EXISTS (SELECT 1 FROM canon.mrt_resolved_templates WHERE basis = ?) " ++
    "AND NOT EXISTS (SELECT 1 FROM canon.mrt_resolved_templates WHERE basis <> ?) " ++
    "THEN true ELSE error('Atom projection Model basis is no longer published') END;",
    [toJson basis, toJson basis, toJson basis]⟩

def create_projection_attempts : SqlStatement :=
  ⟨"CREATE TEMP TABLE c217_attempts (path VARCHAR PRIMARY KEY, id VARCHAR, " ++
    "version UBIGINT CHECK (version > 0), code VARCHAR, message VARCHAR, " ++
    "unchanged BOOLEAN NOT NULL DEFAULT false, CHECK (NOT unchanged OR code IS NULL), " ++
    "CHECK ((code IS NULL) = (message IS NULL)), " ++
    "CHECK (code IS NOT NULL OR (id IS NOT NULL AND version IS NOT NULL)));", []⟩

/-- Check the retained candidates independently of the owner's preparation SQL. -/
def check_projection_coverage (mode : ProjectionMode) : SqlStatement :=
  let path := Schema.quote_identifier Anechoic.Model.Atom.Header.Carrier.File.path.ref.path
  let id := Schema.quote_identifier Anechoic.Model.Atom.Header.Identity.id.ref.path
  let version := Schema.quote_identifier Anechoic.Model.Atom.Header.Revision.version.ref.path
  let affected := " IN (SELECT unnest(?::JSON::VARCHAR[]))"
  let (delimited, removed_scope, parameters) := match mode with
    | .affected paths => ("WHERE filepath" ++ affected, " AND published." ++ path ++ affected,
        [toJson (toJson paths).compress, toJson (toJson paths).compress])
    | _ => ("", "", [])
  ⟨"WITH candidates AS (SELECT filepath FROM temp.main.c217_staged_atoms " ++ delimited ++ ") " ++
    "SELECT CASE WHEN EXISTS (SELECT 1 FROM candidates " ++
    "ANTI JOIN temp.main.c217_attempts AS attempt ON candidates.filepath = attempt.path) " ++
    "THEN error('Staged Atom has no projection outcome') " ++
    "WHEN EXISTS (SELECT 1 FROM temp.main.c217_attempts AS attempt " ++
    "ANTI JOIN temp.main.c217_staged_atoms AS staged ON attempt.path = staged.filepath) " ++
    "THEN error('Atom projection outcome has no staged source') " ++
    "WHEN EXISTS (SELECT 1 FROM temp.main.c217_attempts AS attempt JOIN atom_processor.mrt_atoms AS published " ++
    "ON attempt.path = published." ++ path ++ " WHERE attempt.code IS NOT NULL) " ++
    "THEN error('Rejected Atom still has a published row') " ++
    "WHEN EXISTS (SELECT 1 FROM temp.main.c217_attempts AS attempt WHERE attempt.unchanged AND NOT EXISTS (" ++
    "SELECT 1 FROM temp.main.c217_rows AS projected JOIN atom_processor.mrt_atoms AS published " ++
    "ON published." ++ path ++ " = projected.path " ++
    "WHERE projected.path = attempt.path AND published." ++ id ++ " = attempt.id " ++
    "AND published." ++ version ++ " = attempt.version AND published IS NOT DISTINCT FROM projected.atom)) " ++
    "THEN error('Unchanged Atom has no matching published row') " ++
    "WHEN EXISTS (SELECT 1 FROM atom_processor.mrt_atoms AS published WHERE NOT EXISTS (" ++
    "SELECT 1 FROM temp.main.c217_staged_atoms AS staged WHERE staged.filepath = published." ++ path ++
    ")" ++ removed_scope ++ ") THEN error('Removed Atom still has a published row') ELSE true END;", parameters⟩

/-- An admitted Atom can also carry Relation issues recorded in preparation. -/
def publish_rows_and_rejections : SqlStatement :=
  let path := Schema.quote_identifier Anechoic.Model.Atom.Header.Carrier.File.path.ref.path
  let id := Schema.quote_identifier Anechoic.Model.Atom.Header.Identity.id.ref.path
  let version := Schema.quote_identifier Anechoic.Model.Atom.Header.Revision.version.ref.path
  ⟨"WITH written AS (INSERT INTO atom_processor.mrt_atoms BY NAME " ++
    "SELECT unnest(rows.atom) FROM temp.main.c217_rows AS rows " ++
    "JOIN temp.main.c217_attempts AS attempt ON rows.path = attempt.path " ++
    "WHERE attempt.code IS NULL AND NOT attempt.unchanged AND rows.atom." ++ path ++ " = attempt.path " ++
    "AND rows.atom." ++ id ++ " = attempt.id AND rows.atom." ++ version ++ " = attempt.version " ++
    "RETURNING " ++ path ++ " AS path) " ++
    "INSERT INTO atom_processor.ops_parse_atom_issues (path, id, version, code, message) " ++
    "SELECT attempt.path, attempt.id, attempt.version, " ++
    "COALESCE(attempt.code, error('Admitted Atom did not publish')), attempt.message " ++
    "FROM temp.main.c217_attempts AS attempt ANTI JOIN written USING (path) WHERE NOT attempt.unchanged;", []⟩

structure RetainedStage where
  attempt_id : String
  generation : String
  commit_id : String

def projection_statements (columns : List Schema.Column) (model_basis : String) (staged : RetainedStage) (mode : ProjectionMode)
    (program : ProjectionSqlProgram) (templates : List ProjectionTemplate := []) : Except String (List SqlStatement) := do
  unless program.model_basis == model_basis && program.staging_commit_id == staged.commit_id &&
      program.mode == mode &&
      !program.generation.trimAscii.isEmpty &&
      !program.prepare.sql.trimAscii.isEmpty do
    throw "SQL projection program disagrees with the admitted Model or staging plan"
  let install := mode == .install || mode == .replace_schema
  let drops : List SqlStatement := if mode == .replace_schema then
      [⟨"DROP VIEW atom_processor.mrt_current_hashes;", []⟩, ⟨"DROP TABLE atom_processor.mrt_atoms;", []⟩]
    else []
  let definitions := if install then drops ++ [⟨Schema.create_table columns, []⟩] else []
  let view := if install then [⟨current_formal_hash_view, []⟩] else []
  return [require_model_basis model_basis,
      Anechoic.AnechoicLoad.StageSql.pin_generation staged.attempt_id staged.generation,
      Anechoic.AnechoicLoad.StageSql.staged_rows] ++ definitions ++
    [stage_template_bindings templates, normalized_staged_atoms,
     ⟨Schema.create_projection_rows columns, []⟩, create_projection_attempts] ++
    (program.prepare :: program.rest) ++ [check_projection_coverage mode, publish_rows_and_rejections] ++ view ++
    [⟨"DROP TABLE temp.main.c217_rows;", []⟩, ⟨"DROP TABLE temp.main.c217_attempts;", []⟩,
     ⟨"DROP VIEW temp.main.c217_normalized_atoms;", []⟩, ⟨"DROP TABLE temp.main.c217_template_bindings;", []⟩,
     ⟨"DROP VIEW temp.main.c217_staged_atoms;", []⟩, ⟨"DROP TABLE temp.main.c217_staging_pin;", []⟩]

end Anechoic.AtomPublication
