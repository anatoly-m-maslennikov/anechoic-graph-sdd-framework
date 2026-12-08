# Project Config Atom Manifest

## Meaning

Project Config is the configuration family of Atom.
It inherits the Templates declared for it in the compiled Model.
A Template is optional unless the chosen subtype requires it.

## Formal Manifest

```lean
def project_config_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//project_config", is_narrower_than, atom.ref.name⟩

def project_config_atom_family : NodeRef × AtomFamily :=
  (⟨project_config_atom_parent.source⟩, .project_config)
```

## Formal Validation

```lean
theorem project_config_atom_binding_valid :
    (project_config_atom_parent.relation.name, project_config_atom_parent.target) =
      (is_narrower_than.name, atom.ref.name) ∧
    project_config_atom_family = (⟨project_config_atom_parent.source⟩, .project_config) := ⟨rfl, rfl⟩
```
