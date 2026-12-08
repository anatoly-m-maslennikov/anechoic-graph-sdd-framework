import compiled_atom_model

namespace Anechoic.Programmatic.Model.CurrentChecks

open Anechoic.Programmatic.Endpoint

private abbrev Fields := List (String × Value)

private def text (record : Fields) (key : String) : Option String :=
  match record.lookup key with
  | some (.text value) => some value
  | _ => none

private def object (value : Option Value) (nullable := false) : Option Fields :=
  match value with
  | none => some []
  | some (.object fields) => some fields
  | some .nullValue => if nullable then some [] else none
  | _ => none

private def nonblank (value : String) : Bool :=
  value.toList.any fun char =>
    let code := char.toNat
    !(decide (9 ≤ code ∧ code ≤ 13) || decide (28 ≤ code ∧ code ≤ 32) ||
      decide (8192 ≤ code ∧ code ≤ 8202) ||
      [133, 160, 5760, 8232, 8233, 8239, 8287, 12288].contains code)

private def digits (value : String) : Bool :=
  !value.isEmpty && value.toList.all fun char => decide ('0' ≤ char ∧ char ≤ '9')

def check_atom_identity (atom : Fields) : Bool := Id.run do
  let some atom_id := text atom "atom_id" | return false
  let some (.integer version) := atom.lookup "version" | return false
  let [atom_prefix, family, number] := atom_id.splitOn "-" | return false
  let marker := text atom "family_marker"
  let revision := s!"{atom_id}@{version}"
  return !atom_prefix.isEmpty && atom_prefix.toList.all (fun char => decide ('A' ≤ char ∧ char ≤ 'Z')) &&
    (marker == some family || (marker == some "C" && family == "P")) && digits number &&
    (text atom "ref_id" == some revision || text atom "ref_id" == some (revision ++ "-draft"))

def check_project_manifest (project : Fields) : Bool := Id.run do
  let some parameters := object (project.lookup "parameters") | return false
  let some mcp := object (parameters.lookup "project_mcp") | return false
  let whitelist_count := match project.lookup "viewpoint_whitelist" with
    | none | some .nullValue => 0
    | _ => 1
  let release_is_boolean := match mcp.lookup "release_workflows_enabled" with
    | none | some (.boolean _) => true
    | _ => false
  return (text project "name").any nonblank && (text project "prefix").any nonblank &&
    decide (parameters.length + 2 + whitelist_count ≤ 20) && release_is_boolean

def check_purpose (purpose : Fields) : Bool :=
  (text purpose "purpose").any nonblank

def check_contract (contract : Fields) : Bool :=
  (text contract "guarantee").any nonblank

def check_component_seed_manifest (seed : Fields) : Bool :=
  (text seed "component_seed_id").any fun id =>
    "CS".isPrefixOf id && digits (String.ofList (id.toList.drop 2))

private def valid_layer (value : Option Value) (nullable := false) : Bool :=
  match value with
  | none => true
  | some .nullValue => nullable
  | some (.integer layer) => decide (0 ≤ layer)
  | _ => false

private def valid_peer_access (value : Option Value) : Bool :=
  match value with
  | none => true
  | some (.text access) => ["peer-open", "peer-closed"].contains access
  | _ => false

def check_component_manifest (manifest : Fields) : Bool := Id.run do
  if !(text manifest "component_id").any nonblank || !(text manifest "name").any nonblank ||
      !valid_layer (manifest.lookup "layer") true then
    return false
  let some boundaries := object (manifest.lookup "boundaries") true | return false
  let some code := object (boundaries.lookup "code") | return false
  let some process := object (boundaries.lookup "process") | return false
  if !valid_peer_access (code.lookup "peer_access") then return false
  let .boolean runtime := (process.lookup "runtime").getD (.boolean false) | return false
  let valid_host := match process.lookup "host" with
    | none => true
    | some (.text host) => !runtime && nonblank host
    | _ => false
  if !valid_host then return false
  if !runtime then
    return ["layer", "peer_access", "entry_points"].all fun key => (process.lookup key).isNone
  let some (.array entries) := process.lookup "entry_points" | return false
  return valid_layer (process.lookup "layer") && valid_peer_access (process.lookup "peer_access") &&
    !entries.isEmpty && entries.all (fun entry => match entry with
      | .text value => nonblank value
      | _ => false)

example : check_atom_identity [("atom_id", .text "AN-P-12"), ("family_marker", .text "C"),
    ("version", .integer 2), ("ref_id", .text "AN-P-12@2-draft")] = true ∧
    check_atom_identity [("atom_id", .text "AN-S-12"), ("family_marker", .text "S"),
      ("version", .integer 2), ("ref_id", .text "AN-S-12@1")] = false := by native_decide

example : check_project_manifest [("name", .text "Project"), ("prefix", .text "AN")] = true ∧
    check_project_manifest [("name", .text "Project"), ("prefix", .text "AN"),
      ("parameters", .object [("project_mcp", .object [("release_workflows_enabled", .integer 0)])])] =
      false := by decide

example : check_purpose [("purpose", .text "  ")] = false ∧
    check_contract [("guarantee", .text "Produces a Result")] = true := by decide

example : check_component_seed_manifest [("component_seed_id", .text "CS7")] = true ∧
    check_component_seed_manifest [("component_seed_id", .text "CS")] = false := by native_decide

example :
    let component := [("component_id", .text "C201"), ("name", .text "Engine Runtime")]
    check_component_manifest (component ++ [("boundaries", .object [("process",
      .object [("runtime", .boolean true), ("entry_points", .array [.text "Start"])])])]) = true ∧
    check_component_manifest (component ++ [("boundaries", .object [("process",
      .object [("entry_points", .array [.text "Start"])])])]) = false := by decide

end Anechoic.Programmatic.Model.CurrentChecks
