---
Atom Family: SPEC
Atom ID: AN-S-5867
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
State:
  Status: draft
  Version: 1
---

## Summary

Import Manifest Template Manifest

## Meaning

An Import Manifest is an Endpoint Manifest for an imported binding. Its formal Identity names the registry, package, and module.
Its formal Contract lists the callable bindings selected from that module. Its Solution binds that module and those callables. A binding can name an exported callable or a callable member
reached through an exported symbol.

A Solution declares which modules it uses. Each imported supporting
Endpoint has an Import Contract with a request, reply, effects, and an
import binding. The binding must resolve to a callable declared by an
Import Manifest. The imported library supplies the implementation.
Environment manifests and lockfiles own dependency installation and versions.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_entry_manifest_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def import_manifest_template : AtomTemplate where
  name := "Import Manifest"
  scope := .project
  parent := entry_manifest_template.ref
  token := "import_manifest"

def import_manifest_template_parent : ModelRelationFact :=
  ⟨import_manifest_template.ref.name, is_narrower_than, import_manifest_template.parent.name⟩

end Anechoic.Model
```
