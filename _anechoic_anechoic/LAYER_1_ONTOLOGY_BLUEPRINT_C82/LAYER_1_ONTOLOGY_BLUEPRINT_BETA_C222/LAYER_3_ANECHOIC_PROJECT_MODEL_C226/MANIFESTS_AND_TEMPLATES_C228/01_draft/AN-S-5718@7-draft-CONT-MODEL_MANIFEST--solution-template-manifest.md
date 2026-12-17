---
Atom Family: SPEC
Atom ID: AN-S-5718
Concern:
  Subject: Solution
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5718@6
State:
  Status: draft
  Version: 7
---

## Summary

Solution Template Manifest

## Meaning

A Solution describes how a Component satisfies its API Contract.
The Solution is a separate Spec Atom.

Within the Solution section, declare implementation imports first, then
supporting Endpoints, then Solution functions. A Solution has one function marked
`@[solution_function]` for each public Component Endpoint it implements.

## Implementation imports

Declare the direct implementation imports of each Endpoint Solution in a
separate Lean definition named `imports` and marked `@[imports]`. Place it
under the qualified name of the corresponding `@[solution_function]`.
Its result has type `SolutionImports`, the same list of typed import
references used by the API access declaration. Use an empty list when the
Solution has no direct implementation imports.

Each declared import must be permitted by the Endpoint Contract and
applicable Component boundaries. An imports declaration describes the
Solution's dependencies. The Contract and Component boundaries grant access.

Compare declared imports with observed direct implementation edges when
the edges can be attributed to the Solution function. Keep an edge at
module scope if the analysis can only attribute it to the enclosing module.
Lean module imports bring the formal declarations into scope during
compilation.

## Supporting Endpoints

Declare a callable imported operation as a supporting Endpoint with an
`ImportContract`. The Contract declares the request, reply, and effects.
The import binding identifies the source module and its exported symbol.
The source module must appear in the Solution's `imports` declaration.
Its import binding must resolve to a callable declared by an Import Manifest.

The imported symbol provides the supporting Endpoint's implementation.
Declare one `@[solution_function]` for each public Component Endpoint
implemented by the Solution.

### Main external libraries

Use `@[imports]` to record the main direct external libraries at the scope
that uses them. Name the definition `imports` in each scope. Declare libraries
shared by a browser Solution at Component scope and test-only libraries
at test package scope. A library used by one
Endpoint may be declared with that Endpoint's Solution. Record direct package
names and omit transitive packages and incidental utilities from this inventory.

The inventory records dependency selections. Peer access still requires
permission from the Endpoint Contract and Component boundaries. Each
validation run discovers the declarations in the compiled inventory
modules and checks them in a separate validator module.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_specification_atom_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def solution_template : AtomTemplate where
  name := "Solution"
  scope := .project
  parent := spec_atom_family.node_ref
  token := "solution"

def solution_template_parent : ModelRelationFact :=
  ⟨solution_template.ref.name, is_narrower_than, solution_template.parent.name⟩

end Anechoic.Model
```
