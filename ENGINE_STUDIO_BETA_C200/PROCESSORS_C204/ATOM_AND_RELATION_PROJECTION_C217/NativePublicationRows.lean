import BootstrapCarrierValidation
import AtomProjectionScoped

namespace Anechoic.C217.Native

open Lean Anechoic.Model Anechoic.RelationModel Anechoic.AtomPublication
open Anechoic.LocalDatabase (SqlStatement)
open Anechoic.C217.Bootstrap (Carrier Result retainedHeader)

private def key (fields : List String) : String := Schema.column_name fields

private def publishedAtom (row : Carrier) (header : Json) (revision : AtomRevision)
    (component_id role resolved_template : String) : Except String Json := do
  let directive ← header.getObjVal? "context"
  let state ← header.getObjVal? "state"
  let viewpoint ← directive.getObjVal? "viewpoint"
  let context ← if revision.family == .project_config then
    pure [("Header.Directive.Project Config.Viewpoint", viewpoint)]
  else
    pure [(key Atom.Header.Directive.Specification.tier.ref.path, ← header.getObjVal? "tier"),
      (key Atom.Header.Directive.Specification.viewpoint.ref.path, viewpoint)]
  let concern := (header.getObjVal? "concern").toOption.toList.flatMap fun value =>
    [("subject", "Subject"), ("path", "Path"), ("relation", "Relation")].filterMap fun (field, label) =>
      (value.getObjVal? field).toOption.map (key ["Header", "Concern", label], ·)
  return Json.mkObj (context ++ concern ++ [
    (key Atom.Header.Carrier.File.path.ref.path, toJson row.path),
    (key Atom.Header.Carrier.File.name.ref.path, toJson row.filename),
    (key Atom.Header.Identity.node_kind.ref.path, toJson atom.ref.name),
    (key Atom.Header.Identity.role.ref.path, toJson role),
    (key Atom.Header.Identity.id.ref.path, toJson revision.atom_id),
    (key Atom.Header.Revision.version.ref.path, toJson revision.version),
    (key Atom.Header.Revision.status.ref.path, toJson revision.status),
    (key Atom.Header.Revision.ref_id.ref.path, toJson (atom_revision_ref_id revision)),
    (key Atom.Header.Revision.updated_at.ref.path, (state.getObjVal? "updated_at").toOption.getD .null),
    (key Atom.Header.Directive.template.ref.path, .str resolved_template),
    (key (Atom.Header.relations.ref.path ++ [is_contained_by.name]), toJson component_id)])

private def planRow (result : Result) : Except String Json := do
  let row := result.source
  let path := ("path", toJson row.path)
  if let some message := result.issue then
    return Json.mkObj [path, ("code", toJson "instance_invalid"), ("message", toJson message),
      ("id", .null), ("version", .null), ("component", .null), ("atom", .null)]
  let some component_id := result.component_id | throw "Admitted Atom has no scoped Component"
  let header ← retainedHeader row.header
  let state ← header.getObjVal? "state"
  let family : AtomFamily := if result.project_config_role.isSome then .project_config else .spec
  let revision : AtomRevision := ⟨← header.getObjValAs? String "atom_id", ← state.getObjValAs? Nat "version",
    family, ← state.getObjValAs? String "status"⟩
  let projected ← publishedAtom row header revision component_id
    (result.project_config_role.getD "Specification") result.template
  return Json.mkObj [path, ("id", toJson revision.atom_id), ("version", toJson revision.version),
    ("component", toJson component_id), ("atom", projected), ("code", .null), ("message", .null)]

private def stageRows (rows : List Json) : SqlStatement :=
  ⟨"CREATE TEMP TABLE c217_plan_rows AS SELECT unnest(item) FROM (SELECT unnest(json_transform_strict(?::JSON, " ++
     "'[{\"path\":\"VARCHAR\",\"id\":\"VARCHAR\",\"version\":\"UBIGINT\",\"code\":\"VARCHAR\",\"message\":\"VARCHAR\",\"component\":\"VARCHAR\",\"atom\":\"JSON\"}]')) AS item);",
    [toJson (toJson rows).compress]⟩

def lowering (columns : List Schema.Column) (results : List Result) : Except String (SqlStatement × List SqlStatement) := do
  let rows ← results.mapM planRow
  -- JSON's strict transformer has no BIGNUM codec. Pass its exact decimal text
  -- and let the already typed c217_rows STRUCT do the checked BIGNUM cast.
  let shape := (Json.mkObj (columns.map fun column =>
    (key column.path, toJson ((Schema.column_type column).replace "BIGNUM" "VARCHAR")))).compress
  -- DuckDB binds the return STRUCT type at prepare time, before parameters are bound.
  let shapeLiteral := "'" ++ shape.replace "'" "''" ++ "'"
  return (stageRows rows, [
    ⟨"INSERT INTO temp.main.c217_attempts (path,id,version,code,message) SELECT path,id,version,code,message FROM temp.main.c217_plan_rows;", []⟩,
    -- The exact source guard has already compared staged content to the
    -- validated bytes. Read that content in-place rather than sending it twice.
    ⟨"INSERT INTO temp.main.c217_rows SELECT p.path, json_transform_strict((SELECT json_group_object(k.key, " ++
      "CASE WHEN starts_with(k.key, 'Content.') THEN json_extract(s.content, '/' || replace(replace(substr(k.key, 9), '~', '~0'), '/', '~1')) " ++
      "ELSE json_extract(p.atom, '/' || replace(replace(k.key, '~', '~0'), '/', '~1')) END) " ++
      "FROM json_each(" ++ shapeLiteral ++ ") k), " ++ shapeLiteral ++ ") " ++
      "FROM temp.main.c217_plan_rows p JOIN temp.main.c217_staged_atoms s " ++
      "ON s.filepath = p.path WHERE p.code IS NULL;", []⟩,
    ⟨"INSERT INTO atom_processor.int_parsed_atoms (id,version,path,formal_sections,relations) " ++
      "SELECT p.id,p.version,p.path,n.formal_sections,json_object('IS_CONTAINED_BY',p.component) " ++
      "FROM temp.main.c217_plan_rows p JOIN temp.main.c217_normalized_atoms n ON n.filepath = p.path WHERE p.code IS NULL;", []⟩,
    ⟨"INSERT INTO atom_processor.int_parsed_atom_relations (source,source_version,relation,target) " ++
      "SELECT id,version,'IS_CONTAINED_BY',component FROM temp.main.c217_plan_rows WHERE code IS NULL;", []⟩,
    ⟨"DROP TABLE temp.main.c217_plan_rows;", []⟩])

end Anechoic.C217.Native
