---
Atom Family: SPEC
Atom ID: AN-S-5724
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5724@3
  - AN-S-5724@2
  - AN-S-5724@1
State:
  Status: draft
  Version: 4
---

## Summary

Template Scope Declaration

## Meaning

A Template declares the kind of artifact it governs.
The four scopes are Model, Project, Ticket, and Project Config.

An authored definition of the shared ontology is a **Manifest**. An authored
artifact of a concrete Project is a **Declaration**, including a Project's
own Model extensions. **Declared Package** is the canonical package form.
This naming rule concerns who owns the authored artifact, not the scope of
the Template being defined: a shared ontology Manifest can define a Template
for Project Declarations. In particular a shared Model Manifest and a
Project's Model Declaration are not interchangeable names just because both
can carry Model rules. Project Declaration, Component Declaration, and
Declared Package keep separate canonical Project template identities.
Do not rename tickets, unrelated inventories, or the Lean language's concept
of a declaration.

Use canonical terms in authored and emitted artifacts. Resolve historical
spellings at intake only. Resolve against the origin admitted independently
of the spelling; never switch that origin or grant authority from the
carrier's template field. A compatibility alias does not create a second
identity. Retain historical
revisions unchanged. The executable table below covers only the Model and Project carrier names
in this terminology migration. Unlisted templates still use their own
admission rules. Change a migrated carrier's filename, extracted Lean module
and references together; an alias is not an alternate module identity.
This draft still uses the current carrier template so it can be admitted
before the ontology carriers themselves are migrated.

## Formal Declaration

```lean
namespace Anechoic.Model

inductive TemplateScope where
  | model | project | ticket | project_config
  deriving DecidableEq, Repr

inductive DefinitionOrigin where
  | sharedOntology | realProject
  deriving DecidableEq, Repr

inductive DefinitionName where
  | manifest | declaration
  deriving DecidableEq, Repr

def DefinitionOrigin.canonicalName : DefinitionOrigin → DefinitionName
  | .sharedOntology => .manifest
  | .realProject => .declaration

private def modelDefinitionStems : List String :=
  ["model", "node", "property", "relation", "axis", "derived_property", "derived_relation",
   "constraint", "validation", "lifecycle", "workflow"]

private def modelDefinitionTokens : List (String × String) :=
  modelDefinitionStems.map fun stem => (stem ++ "_manifest", stem ++ "_declaration")

private def projectDefinitionTokens : List (String × String) :=
  [("project_manifest", "project_declaration"), ("component_manifest", "component_declaration"),
   ("declared_package_manifest", "declared_package")]

/-- A spelling lookup for an already admitted source origin. It grants no
    authority and does not admit a historical section layout as current. -/
def DefinitionOrigin.canonicalToken (origin : DefinitionOrigin) (token : String) : Option String :=
  let pairs := match origin with
    | .sharedOntology => modelDefinitionTokens
    | .realProject => modelDefinitionTokens ++ projectDefinitionTokens
  let selected := pairs.find? fun (manifest, declaration) => token == manifest || token == declaration
  selected.map (match origin with | .sharedOntology => Prod.fst | .realProject => Prod.snd)

end Anechoic.Model
```
