## Summary

Project Config Atom Manifest

## Meaning

Project Config is the configuration family of Atom.
It inherits the Templates declared for it in the compiled Model.
A Template is optional unless the chosen subtype requires it.

## Formal Manifest

```lean
def project_config_atom_parent : ModelRelationFact :=
  ⟨"Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Project Config", is_narrower_than, atom.ref.name⟩

def project_config_atom_family : NodeRef × AtomFamily :=
  (⟨project_config_atom_parent.source⟩, .project_config)
```
