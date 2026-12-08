## Summary

IS_CONTAINED_BY

## Meaning

Relate a member to its direct logical container.
Each Atom has one container, either a Component or an Atom.

## Formal Manifest

```lean
def is_contained_by : Relation where
  name := "IS_CONTAINED_BY"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["Graph", "Carrier", "Actor", "Model/Anechoic Lean eDSL"] }
      target := { level := .model_entities, allowed_types := ["Model"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node", "Graph/Relation", "Graph/Axis"] }
      target := { level := .model_entities, allowed_types := ["Graph"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Filesystem", "Carrier/Database"] }
      target := { level := .model_entities, allowed_types := ["Carrier"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Filesystem/Folder", "Carrier/Filesystem/File"] }
      target := { level := .model_entities, allowed_types := ["Carrier/Filesystem"] } },
    { source := { level := .model_entities, allowed_types := ["Carrier/Database/Database Record"] }
      target := { level := .model_entities, allowed_types := ["Carrier/Database"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Axis$Temporality/Continuant", "Graph/Axis$Temporality/Occurrent"] }
      target := { level := .model_entities, allowed_types := ["Graph/Axis$Temporality"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts", "Graph/Node//Artifact//SSOT//Prescribed/Structure"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Family", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Companion Container"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts", "Graph/Node//Artifact//SSOT//Realization/Structure"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Asset", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Prompt"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure/Package"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Structure"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit"] }
      target := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module"] } },
    { source := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL/Classes", "Model/Anechoic Lean eDSL/Functions"] }
      target := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL"] } },
    { source := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL/Classes/Format", "Model/Anechoic Lean eDSL/Classes/Cardinality"] }
      target := { level := .model_entities, allowed_types := ["Model/Anechoic Lean eDSL/Classes"] } },
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"] } },
    { source := { level := .model_entities, allowed_types := ["Property"] }
      target := { level := .model_entities, allowed_types := ["Graph"] } },
    { source := { level := .model_entities, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom"] }
      target := { level := .model_entities, allowed_types := ["ProjectModel"] } }
  ]
  definition := .ssot
  acyclic := true
  endpoint_constraints := [
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Project Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Purpose//Project Goal", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Seed Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Contract//Project Contract", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"] },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec", other_count := some ⟨0, some 0⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Component Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Axiom", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec"], other_count := some ⟨1, some 1⟩ },
    { side := .source, applies_to := some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Entry Manifest", allowed_other_types := some ["Graph/Node//Artifact//SSOT//Prescribed/Structure/Component"], other_count := some ⟨1, some 1⟩ }
  ]

def is_contained_by_parent : ModelRelationFact :=
  relation_instance_parent is_contained_by
```
