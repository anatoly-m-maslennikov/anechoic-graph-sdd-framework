import PublishedAtomSchema
import LocalDatabase
import PipelineDataFlow

namespace Anechoic.CanonAtomInputs

open Anechoic.Model
open Anechoic.AtomPublication.Schema (quote_identifier)
open Anechoic.LocalDatabase (SqlStatement)
open Lean (toJson)

private def source_columns : List (List String × String) :=
  [(Atom.Header.Identity.id.ref.path, "id"), (Atom.Header.Revision.version.ref.path, "version"),
   (Atom.Header.Carrier.File.name.ref.path, "name"), (Atom.Header.Carrier.File.path.ref.path, "path"),
   (Atom.Header.Identity.role.ref.path, "role"), (Atom.Header.Directive.template.ref.path, "template")]

private def body_section (name alias : String) : List String × String :=
  (Atom.content.ref.path ++ [name], alias)

private def query (roles : List String) (fields : List (List String × String)) : SqlStatement :=
  let aliases := source_columns ++ fields
  let columns := aliases.map fun (path, alias) =>
    quote_identifier path ++ " AS " ++ quote_identifier [alias]
  let placeholders := String.intercalate ", " (roles.map fun _ => "?")
  ⟨"SELECT " ++ String.intercalate ", " columns ++ " FROM atom_processor.mrt_atoms WHERE " ++
    quote_identifier Atom.Header.Revision.status.ref.path ++ " = ? AND " ++
    quote_identifier Atom.Header.Identity.role.ref.path ++ " IN (" ++ placeholders ++ ") ORDER BY " ++
    String.intercalate ", " (Anechoic.AtomPublication.Schema.revision_key.map quote_identifier) ++ ";",
    toJson "active" :: roles.map toJson⟩

def model : SqlStatement :=
  query project_config_atom_roles
    [(Atom.Header.Directive.«Project Config».viewpoint.ref.path, "viewpoint"),
     body_section "Formal Declaration" "formal_manifest"]

def structure_input : SqlStatement :=
  query [specification_atom_role]
    [body_section "Formal Identity" "formal_identity", body_section "Formal Endpoints" "formal_endpoints"]

def architecture : SqlStatement :=
  query [specification_atom_role]
    [body_section "Formal Identity" "formal_identity", body_section "Formal Endpoints" "formal_endpoints",
     body_section "Formal Access" "formal_access", body_section "Formal Contract" "formal_contract",
     body_section "Formal Solution" "formal_solution"]

end Anechoic.CanonAtomInputs
