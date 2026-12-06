import project.anechoic_model

namespace Anechoic.Programmatic.Model

open Lean Anechoic.Programmatic.Endpoint.AtomPolicy

private def atom_address : String :=
  "MODEL//ANECHOIC <+ Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"

private def binding_at (suffix : String) : Except String Json := do
  let some row := compiled_model.declarations.find? (·.subject == atom_address ++ suffix)
    | throw s!"Missing Atom declaration {suffix}"
  pure row.binding

#guard (do
    let atom ← (← binding_at "").getObjVal? "arguments"
    let identity ← atom.getObjValAs? (List String) "identity_properties"
    pure (identity == atom_manifest.identity &&
      atom_manifest.root_properties.all (fun name => (binding_at ("." ++ name)).isOk))
  : Except String Bool).toOption == some true

#guard (do
    let specification ← binding_at "//Specification"
    let classes ← specification.getObjValAs? (Array Json) "classes"
    let some spec_class := classes[0]? | throw "Missing Specification class"
    let bases ← spec_class.getObjValAs? (List String) "bases"
    let fields ← spec_class.getObjValAs? (Array Json) "fields"
    let family ← (← binding_at ("." ++ specification_manifest.property_path)).getObjVal? "arguments"
    let allowed ← family.getObjValAs? (List String) "allowed_values"
    pure (bases == [specification_manifest.base_entity] && fields.isEmpty &&
      allowed.contains specification_manifest.required_value)
  : Except String Bool).toOption == some true

#guard (do
    let atom ← (← binding_at "").getObjVal? "arguments"
    let rules ← atom.getObjVal? "instance_relation_constraints"
    let containment ← rules.getObjVal? atom_containment.relation_name
    let exact_count ← containment.getObjValAs? Nat "targets_per_source"
    let paths ← containment.getObjValAs? (List String) "target_entity_paths"
    let targets := paths.filterMap (fun path => (path.splitOn "/").getLast?)
    pure (atom_containment.source_entity == "Atom" &&
      exact_count == atom_containment.targets_per_source.minimum &&
      some exact_count == atom_containment.targets_per_source.maximum &&
      targets == atom_containment.target_entities)
  : Except String Bool).toOption == some true

#guard
  atom_containment.accepts ["Component"] && atom_containment.accepts ["Atom"] &&
  !atom_containment.accepts [] && !atom_containment.accepts ["Atom", "Component"] &&
  !atom_containment.accepts ["Graph"]

#guard (do
    let status ← (← binding_at ("." ++ atom_current_status_group.status_property)).getObjVal? "arguments"
    let group_names ← status.getObjValAs? (List String) "status_group_names"
    pure (group_names.contains atom_current_status_group.name)
  : Except String Bool).toOption == some true

example :
    atom_current_status_group.members .spec = [.ready, .active] ∧
    atom_current_status_group.members .ticket = [.inQueue, .active] ∧
    atom_current_status_group.members .project_config = [.ready, .active] := by decide

#guard (do
    let version ← (← binding_at ("." ++ atom_version_property.property_path)).getObjVal? "arguments"
    let minimum ← version.getObjValAs? Nat "minimum_value"
    pure (minimum == atom_version_property.minimum_value)
  : Except String Bool).toOption == some true

example : atom_version_property.accepts 0 = false ∧
    atom_version_property.accepts 1 = true := by decide

example :
    spec_atom_ids_unique_by_status [⟨⟨"AN-S-123", 1⟩, .spec, .active⟩,
      ⟨⟨"AN-S-123", 2⟩, .spec, .ready⟩] = true ∧
    spec_atom_ids_unique_by_status [⟨⟨"AN-S-123", 1⟩, .spec, .ready⟩,
      ⟨⟨"AN-S-123", 2⟩, .spec, .ready⟩] = false ∧
    spec_atom_ids_unique_by_status [⟨⟨"AN-S-123", 1⟩, .spec, .active⟩,
      ⟨⟨"AN-S-123", 2⟩, .spec, .active⟩] = false := by decide

example :
    other_current_atom_ids_unique [⟨⟨"AN-T-123", 1⟩, .ticket, .inQueue⟩,
      ⟨⟨"AN-T-123", 2⟩, .ticket, .active⟩] = false ∧
    other_current_atom_ids_unique [⟨⟨"AN-C-123", 1⟩, .project_config, .active⟩,
      ⟨⟨"AN-C-123", 2⟩, .project_config, .ready⟩] = false := by decide

example :
    atom_revision_refs_unique [⟨⟨"AN-S-123", 1⟩, .spec, .draft⟩,
      ⟨⟨"AN-S-123", 1⟩, .spec, .archived⟩] = false ∧
    atom_revision_refs_unique [⟨⟨"AN-S-123", 1⟩, .spec, .draft⟩,
      ⟨⟨"AN-S-123", 2⟩, .spec, .archived⟩] = true := by decide

end Anechoic.Programmatic.Model
