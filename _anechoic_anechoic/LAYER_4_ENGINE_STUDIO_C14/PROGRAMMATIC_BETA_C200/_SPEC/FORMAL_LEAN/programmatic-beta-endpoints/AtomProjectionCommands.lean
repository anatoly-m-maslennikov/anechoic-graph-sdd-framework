import AtomProjection
import AtomSectionProjection
import CurrentFormalHashesDDL
import LocalDatabase

namespace Anechoic.AtomPublication

open Anechoic.Model
open Anechoic.LocalDatabase (SqlStatement)
open Lean (Json toJson)

structure PublishedAtom where
  id : String
  version : Nat
  name : String
  path : String
  header : Json
  content : Json
  relations : Json
  derived : List (List String × Json) := []
  deriving Lean.ToJson

structure AtomParseIssue where
  path : String
  id : Option String
  version : Option Nat
  code : String
  message : String

structure ProjectionRows where
  generation : String
  parsed_atoms : List ParsedAtom
  parse_issues : List AtomParseIssue
  published_atoms : List PublishedAtom

def ProjectionRows.parsed_relations (rows : ProjectionRows) : List ParsedRelation :=
  rows.parsed_atoms.flatMap ParsedAtom.edges

private def column_value (atom : PublishedAtom) (column : Schema.Column) : Option Json :=
  let path := column.path
  let relation_path := Atom.Header.relations.ref.path
  if path == Atom.Header.Carrier.File.name.ref.path then some (toJson atom.name)
  else if path == Atom.Header.Carrier.File.path.ref.path then some (toJson atom.path)
  else if path.dropLast == relation_path && column.derived then
    path.getLast?.bind (fun key => (atom.relations.getObjVal? key).toOption)
  else if column.derived then (atom.derived.find? (·.1 == path)).map (·.2)
  else if path.head? == some "Content" then (header_value atom.content path).toOption
  else (header_value atom.header path).toOption

private def scalar_parameter (column : Schema.Column) (value : Json) : Except String Json :=
  let parameter := match column.scalar with
    | .text => value.getStr?.map Json.str
    | .integer => value.getInt?.map (Json.str ∘ toString)
    | .version => value.getNat?.map toJson
    | .boolean => value.getBool?.map Json.bool
  parameter.mapError fun _ => s!"{Schema.column_name column.path}: invalid projected value"

private def column_parameter (atom : PublishedAtom) (column : Schema.Column) : Except String Json :=
  match column_value atom column with
  | none =>
    if Schema.revision_key.contains column.path then
      .error s!"{Schema.column_name column.path}: missing revision key"
    else .ok .null
  | some (.arr values) =>
    if column.multiple then (values.mapM (scalar_parameter column)).map Json.arr
    else .error s!"{Schema.column_name column.path}: expected one value"
  | some value =>
    (scalar_parameter column value).map fun parameter =>
      if column.multiple then .arr #[parameter] else parameter

private def published_row (columns : List Schema.Column) (atom : PublishedAtom) : Except String Json := do
  let fields ← columns.mapM fun column => do
    return (Schema.column_name column.path, ← column_parameter atom column)
  return Json.mkObj fields

private def insert_published (columns : List Schema.Column) (atoms : List PublishedAtom) :
    Except String SqlStatement := do
  let rows ← atoms.mapM (published_row columns)
  let fields := columns.map fun column =>
    -- Decode BIGNUM as text and let DuckDB cast on assignment to the table.
    let input_column := if column.scalar == .integer then { column with scalar := .text } else column
    (Schema.column_name column.path, toJson (Schema.column_type input_column))
  let sql := "INSERT INTO atom_processor.mrt_atoms BY NAME\n" ++
    "SELECT unnest(atom)\nFROM (\n    SELECT unnest(json_transform_strict(?::JSON, ?)) AS atom\n);"
  return ⟨sql, [toJson (toJson rows).compress, toJson (toJson [Json.mkObj fields]).compress]⟩

private def insert_parsed (row : ParsedAtom) : SqlStatement :=
  ⟨"INSERT INTO atom_processor.int_parsed_atoms (id, version, path, formal_sections, relations) " ++
    "VALUES (?, ?, ?, ?::JSON, ?::JSON);",
    [toJson row.id, toJson row.version, toJson row.path, toJson row.formal_sections.compress,
     toJson row.relations.compress]⟩

private def insert_relation (edge : ParsedRelation) : SqlStatement :=
  ⟨"INSERT INTO atom_processor.int_parsed_atom_relations (source, source_version, relation, target) " ++
    "VALUES (?, ?, ?, ?);",
    [toJson edge.source, toJson edge.source_version, toJson edge.relation, toJson edge.target]⟩

private def insert_issue (issue : AtomParseIssue) : SqlStatement :=
  ⟨"INSERT INTO atom_processor.ops_parse_atom_issues (path, id, version, code, message) VALUES (?, ?, ?, ?, ?);",
    [toJson issue.path, toJson issue.id, toJson issue.version, toJson issue.code, toJson issue.message]⟩

private def require_model_basis (basis : String) : SqlStatement :=
  ⟨"SELECT CASE WHEN (SELECT count(*) FROM canon.mrt_model) = 1 " ++
    "AND EXISTS (SELECT 1 FROM canon.mrt_model WHERE basis = ?) " ++
    "AND EXISTS (SELECT 1 FROM canon.mrt_resolved_templates WHERE basis = ?) " ++
    "AND NOT EXISTS (SELECT 1 FROM canon.mrt_resolved_templates WHERE basis <> ?) " ++
    "THEN true ELSE error('Atom projection Model basis is no longer published') END;",
    [toJson basis, toJson basis, toJson basis]⟩

def projection_statements (model_basis : String) (entities : List CompiledEntity) (templates : List ProjectionTemplate)
    (rows : ProjectionRows) : Except String (List SqlStatement) := do
  let columns ← Schema.columns entities (templates.flatMap ProjectionTemplate.column_headings)
  let published ← insert_published columns rows.published_atoms
  let parsed ← rows.parsed_atoms.mapM fun row => do
    let some atom := rows.published_atoms.find? (fun atom => atom.id == row.id && atom.version == row.version)
      | throw "Missing published revision for the formal hash projection"
    return insert_parsed { row with formal_sections := sections_for_hashes atom.content }
  let resets : List SqlStatement :=
    [⟨"DROP VIEW IF EXISTS atom_processor.mrt_current_hashes;", []⟩,
     ⟨"DROP TABLE IF EXISTS atom_processor.mrt_atoms;", []⟩,
     ⟨Schema.create_table columns, []⟩,
     ⟨"DELETE FROM atom_processor.int_parsed_atom_relations;", []⟩,
     ⟨"DELETE FROM atom_processor.int_parsed_atoms;", []⟩,
     ⟨"DELETE FROM atom_processor.ops_parse_atom_issues;", []⟩]
  return [require_model_basis model_basis] ++ resets ++ parsed ++ rows.parsed_relations.map insert_relation ++
    rows.parse_issues.map insert_issue ++ [published, ⟨current_formal_hash_view, []⟩]

end Anechoic.AtomPublication
