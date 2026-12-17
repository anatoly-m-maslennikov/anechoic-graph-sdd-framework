import AtomProjection
import AtomSectionProjection
import CurrentFormalHashesDDL
import LocalDatabase

namespace Anechoic.AtomPublication

open Anechoic.Model
open Anechoic.LocalDatabase (SqlStatement)
open Lean (Json toJson)
open Anechoic.Programmatic (ChangeEffect StagingReceipt)
open Anechoic.Programmatic.Endpoint (AtomProjectionCommit acceptsAtomProjectionCommit)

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
  deriving Lean.ToJson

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

/-- Prior rows are read in the same canonical value representation as the new insert. -/
structure PublicationPath where
  path : String
  atom_rows : List Json
  parsed_rows : List Json
  issues : List Json

structure InstalledProjection where
  publication : Option AtomProjectionCommit
  table_definition : String
  paths : List PublicationPath

inductive ProjectionCoverage where
  | complete
  | affected (paths : List String)

def covers_projection_input (coverage : ProjectionCoverage) (definition model_basis : String)
    (staging : StagingReceipt) (installed : Option InstalledProjection) (source_paths : List String) : Bool :=
  let prior_receipt := installed.bind (·.publication)
  let same_model := prior_receipt.any (·.request.model == model_basis)
  let contiguous := same_model && prior_receipt.any fun receipt =>
    some receipt.request.anechoicGeneration == staging.previousGeneration
  let consistent := prior_receipt.all fun receipt =>
    acceptsAtomProjectionCommit receipt.request receipt && receipt.request.scope == staging.scope &&
      !receipt.request.model.isEmpty && !receipt.request.anechoicGeneration.isEmpty &&
      (!same_model || installed.any (·.table_definition == definition))
  consistent && match coverage with
    | .complete => !contiguous
    | .affected paths =>
      let affected := Std.HashSet.ofList paths
      contiguous && (staging.effects.flatMap ChangeEffect.paths).all affected.contains &&
        source_paths.all affected.contains &&
        (installed.toList.flatMap (·.paths)).all (fun prior => affected.contains prior.path)

private def materialize_parsed (rows : ProjectionRows) : Except String (List ParsedAtom) :=
  rows.parsed_atoms.mapM fun row => do
    let some atom := rows.published_atoms.find? (fun atom => atom.id == row.id && atom.version == row.version)
      | throw "Missing published revision for the formal hash projection"
    return { row with formal_sections := sections_for_hashes atom.content }

private def group_publication_paths (columns : List Schema.Column) (rows : ProjectionRows) (parsed : List ParsedAtom) :
    Except String (Std.HashMap String PublicationPath) := do
  let empty := fun path => (⟨path, [], [], []⟩ : PublicationPath)
  let by_path ← rows.published_atoms.foldlM (init := {}) fun
      (paths : Std.HashMap String PublicationPath) atom => do
    let before := paths.getD atom.path (empty atom.path)
    return paths.insert atom.path { before with atom_rows := (← published_row columns atom) :: before.atom_rows }
  let by_path := parsed.foldl (init := by_path) fun paths row =>
    let before := paths.getD row.path (empty row.path)
    paths.insert row.path { before with parsed_rows := toJson row :: before.parsed_rows }
  return rows.parse_issues.foldl (init := by_path) fun paths issue =>
    let before := paths.getD issue.path (empty issue.path)
    paths.insert issue.path { before with issues := toJson issue :: before.issues }

def publication_paths (columns : List Schema.Column) (rows : ProjectionRows) :
    Except String (Std.HashMap String PublicationPath) := do
  group_publication_paths columns rows (← materialize_parsed rows)

private def PublicationPath.same_rows (left right : PublicationPath) : Bool :=
  let ordered := fun (rows : List Json) => (rows.map Json.compress).mergeSort (· ≤ ·)
  ordered left.atom_rows == ordered right.atom_rows &&
    ordered left.parsed_rows == ordered right.parsed_rows && ordered left.issues == ordered right.issues

private def change_paths (prior : List PublicationPath) (next : Std.HashMap String PublicationPath) : List String :=
  let before := Std.HashMap.ofList (prior.map fun rows => (rows.path, rows))
  let removed := prior.filterMap fun rows =>
    if next.contains rows.path then none else some rows.path
  let replaced := next.toList.filterMap fun (path, rows) =>
    if (before.get? path).any rows.same_rows then none else some path
  (removed ++ replaced).mergeSort (· ≤ ·)

private def delete_paths (paths : List String) : List SqlStatement :=
  let selected_paths := "(SELECT unnest(?::JSON::VARCHAR[]))"
  let parsed := "atom_processor.int_parsed_atoms"
  let versions := "(SELECT id, version FROM " ++ parsed ++ " WHERE path IN " ++ selected_paths ++ ")"
  let id := Schema.quote_identifier Atom.Header.Identity.id.ref.path
  let version := Schema.quote_identifier Atom.Header.Revision.version.ref.path
  let parameter := [toJson (toJson paths).compress]
  [⟨"DELETE FROM atom_processor.int_parsed_atom_relations WHERE (source, source_version) IN " ++
      versions ++ ";", parameter⟩,
   ⟨"DELETE FROM atom_processor.mrt_atoms WHERE (" ++ id ++ ", " ++ version ++ ") IN " ++ versions ++
      ";", parameter⟩,
   ⟨"DELETE FROM " ++ parsed ++ " WHERE path IN " ++ selected_paths ++ ";", parameter⟩,
   ⟨"DELETE FROM atom_processor.ops_parse_atom_issues WHERE path IN " ++ selected_paths ++ ";", parameter⟩]

private def insert_rows (columns : List Schema.Column) (rows : ProjectionRows) (parsed : List ParsedAtom) :
    Except String (List SqlStatement) := do
  let published ← insert_published columns rows.published_atoms
  return parsed.map insert_parsed ++ rows.parsed_relations.map insert_relation ++
    rows.parse_issues.map insert_issue ++ [published]

def projection_statements (model_basis : String) (entities : List CompiledEntity) (templates : List ProjectionTemplate)
    (rows : ProjectionRows) (installed : Option InstalledProjection) : Except String (List SqlStatement) := do
  let columns ← Schema.columns entities (templates.flatMap ProjectionTemplate.column_headings)
  let definition := Schema.create_table columns
  let parsed ← materialize_parsed rows
  if installed.any (fun prior =>
      prior.publication.any (·.request.model == model_basis) && prior.table_definition != definition) then
    throw "The installed table definition disagrees with the published Model basis"
  let check := require_model_basis model_basis
  if let some prior := installed.filter (·.table_definition == definition) then
    let paths := change_paths prior.paths (← group_publication_paths columns rows parsed)
    if paths.isEmpty then return [check]
    let affected := Std.HashSet.ofList paths
    let changed := { rows with
      parsed_atoms := parsed.filter (fun row => affected.contains row.path)
      published_atoms := rows.published_atoms.filter (fun row => affected.contains row.path)
      parse_issues := rows.parse_issues.filter (fun issue => affected.contains issue.path) }
    return check :: delete_paths paths ++ (← insert_rows columns changed changed.parsed_atoms)
  let resets : List SqlStatement :=
    [⟨"DROP VIEW IF EXISTS atom_processor.mrt_current_hashes;", []⟩,
     ⟨"DROP TABLE IF EXISTS atom_processor.mrt_atoms;", []⟩,
     ⟨definition, []⟩,
     ⟨"DELETE FROM atom_processor.int_parsed_atom_relations;", []⟩,
     ⟨"DELETE FROM atom_processor.int_parsed_atoms;", []⟩,
     ⟨"DELETE FROM atom_processor.ops_parse_atom_issues;", []⟩]
  return [check] ++ resets ++ (← insert_rows columns rows parsed) ++ [⟨current_formal_hash_view, []⟩]

end Anechoic.AtomPublication
