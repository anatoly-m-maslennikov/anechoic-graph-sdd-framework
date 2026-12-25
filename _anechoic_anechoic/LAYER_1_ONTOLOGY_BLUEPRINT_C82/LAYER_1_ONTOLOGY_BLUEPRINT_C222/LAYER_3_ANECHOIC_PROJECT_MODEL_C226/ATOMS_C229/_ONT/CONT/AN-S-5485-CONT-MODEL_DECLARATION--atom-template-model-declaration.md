---
Atom Family: SPEC
Atom ID: AN-S-5485
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5485@6
  - AN-S-5485@5
  - AN-S-5485@4
  - AN-S-5485@1
  - AN-S-5485@2
  - AN-S-5485@3
State:
  Status: active
  Version: 7
---

## Summary

Atom Template Model Declaration

## Meaning

An Atom Template names a concrete choice within an Atom family.
The family sets which Templates it accepts and whether it has a default.
Each Template selects one formal language for its formal sections.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

inductive FormalLanguage where
  | lean | sql | json
  deriving DecidableEq, Repr

def FormalLanguage.fence_tag : FormalLanguage → String
  | .lean => "lean"
  | .sql => "sql"
  | .json => "json"

def FormalLanguage.display_name : FormalLanguage → String
  | .lean => "Lean"
  | .sql => "SQL"
  | .json => "JSON"

structure AtomTemplate where
  name : String
  scope : TemplateScope
  parent : NodeRef
  token : String
  aliases : List String := []
  default : Bool := false
  allows_omission : Bool := false
  formal_language : FormalLanguage := .lean
  sections : List String := []

def AtomTemplate.ref (template : AtomTemplate) : NodeRef :=
  ⟨template.parent.name ++ "//" ++ template.name⟩

def AtomTemplate.accepts (template : AtomTemplate) (token : String) : Bool :=
  token == template.token || template.aliases.contains token

def template_in_branch (template : Option NodeRef) (ancestor : NodeRef) : Bool :=
  template.any fun ref => ref == ancestor || ref.name.startsWith (ancestor.name ++ "//")

end Anechoic.Model
```
