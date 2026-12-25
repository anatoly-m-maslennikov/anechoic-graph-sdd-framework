import C213

namespace Anechoic.AtomPublication.Schema

open Anechoic.Model

inductive ScalarType where
  | text | integer | version | boolean
  deriving DecidableEq, Repr

structure Column where
  path : List String
  scalar : ScalarType
  multiple : Bool
  derived : Bool := false
  deriving DecidableEq, Repr

def column_name (path : List String) : String :=
  String.intercalate "." path

def revision_key : List (List String) :=
  [Atom.Header.Identity.id.ref.path, Atom.Header.Revision.version.ref.path]

private def scalar_type (path : List String) (format : Lean.Name) : Except String ScalarType :=
  if format == ``String || format == ``AtomFamily then .ok .text
  else if format == ``Nat && path == Atom.Header.Revision.version.ref.path then .ok .version
  else if format == ``Nat || format == ``Int then .ok .integer
  else if format == ``Bool then .ok .boolean
  else .error s!"{column_name path}: unsupported projected format {format}"

private def property_column (property : EffectiveProperty) : Except String (Option Column) := do
  if property.rules.any (·.values.maximum == some 0) then return none
  let [format] := (property.rules.map (·.format)).eraseDups
    | throw s!"{column_name property.path}: conflicting formats"
  let scalar ← scalar_type property.path format
  let single := property.rules.any fun rule => rule.values.maximum == some 1
  unless property.rules.any (·.occurrences.maximum == some 1) do
    throw s!"{column_name property.path}: expected a named singleton Property"
  return some ⟨property.path, scalar, !single, property.rules.any (·.authority == "Derived")⟩

private def entity_columns (entity : CompiledEntity) : Except String (List Column) := do
  let properties ← entity.properties.filterMapM property_column
  let derived := entity.projected_relations.map fun name =>
    ⟨Atom.Header.relations.ref.path ++ [name], ScalarType.text, true, true⟩
  return properties ++ derived

private def merge_column (columns : List Column) (next : Column) : Except String (List Column) := do
  let name := column_name next.path
  if name.isEmpty || (next.path.any fun label => label.isEmpty || label.contains '\x00') then
    throw "The Model declares an empty or invalid published column name"
  let key := Stage2.projected_column_key name
  match columns.find? (fun column => Stage2.projected_column_key (column_name column.path) == key) with
  | none => return next :: columns
  | some existing =>
    if existing.path != next.path || existing.scalar != next.scalar || existing.derived != next.derived then
      throw s!"{name}: conflicting published column"
    return columns.map fun column =>
      if column.path == next.path then { column with multiple := column.multiple || next.multiple } else column

private def valid_key (fields : List Column) : Bool :=
  let required := fun path scalar =>
    fields.any (fun column => column.path == path && column.scalar == scalar && !column.multiple)
  required Atom.Header.Identity.id.ref.path .text &&
    required Atom.Header.Revision.version.ref.path .version

def columns (entities : List CompiledEntity) (template_sections : List String) : Except String (List Column) := do
  let by_kind ← entities.mapM entity_columns
  unless !by_kind.isEmpty && by_kind.all valid_key do
    throw "Each Atom kind needs the declared ID and Version columns"
  let sections := template_sections.map fun name =>
    ⟨Atom.content.ref.path ++ [name], ScalarType.text, false, false⟩
  let merged ← (by_kind.flatten ++ sections).foldlM merge_column []
  return merged.mergeSort (fun left right => column_name left.path ≤ column_name right.path)

private def sql_type : ScalarType → String
  | .text => "VARCHAR"
  | .integer => "BIGNUM"
  | .version => "UBIGINT"
  | .boolean => "BOOLEAN"

def quote_identifier (path : List String) : String :=
  "\"" ++ (column_name path).replace "\"" "\"\"" ++ "\""

def column_type (column : Column) : String :=
  sql_type column.scalar ++ (if column.multiple then "[]" else "")

private def column_ddl (column : Column) : String :=
  quote_identifier column.path ++ " " ++ column_type column ++
    (if revision_key.contains column.path then " NOT NULL" else "") ++
    (if column.scalar == .version then " CHECK (" ++ quote_identifier column.path ++ " > 0)" else "")

def create_table (generated : List Column) : String :=
  let key := "PRIMARY KEY (" ++ String.intercalate ", " (revision_key.map quote_identifier) ++ ")"
  "CREATE TABLE atom_processor.mrt_atoms (\n    " ++
    String.intercalate ",\n    " (generated.map column_ddl ++ [key]) ++ "\n);"

def create_projection_rows (columns : List Column) : String :=
  "CREATE TEMP TABLE c217_rows (path VARCHAR PRIMARY KEY, atom STRUCT(" ++
    String.intercalate ", " (columns.map fun column => quote_identifier column.path ++ " " ++ column_type column) ++
    ") NOT NULL);"

def table_ddl (entities : List CompiledEntity) (template_sections : List String) : Except String String :=
  (columns entities template_sections).map create_table

end Anechoic.AtomPublication.Schema
