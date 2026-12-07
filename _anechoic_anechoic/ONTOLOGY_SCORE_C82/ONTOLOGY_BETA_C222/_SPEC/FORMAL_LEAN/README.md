# Ontology Beta Lean Model

- [Component Manifest AN-S-5420](../../../01_TIER_1_ARCHITECTURE/AN-S-5420-SPEC-COMPONENT_MANIFEST--declare-ontology-beta.md)
- [General Manifest Template](general-template-manifest.md)
- [Model Template](model-template-manifest.md)
- [Project Model Template](project-model-template-manifest.md)
- [Project Template](project-template-manifest.md)
- [Anechoic Project Model](project-model-manifest.md)
- [Anechoic Project](project-manifest.md)
- [Anechoic Model](model-manifest.md)
  - [Graph](graph-manifest.md)
    - [Node](node-manifest.md)
    - [Relation](relation-manifest.md)
    - [Property](property-manifest.md)
    - [Axis](axis-manifest.md)
      - [Meta Axis](meta-axis-manifest.md)
        - [Requirement](axis-requirement-manifest.md)
      - [Graph Scope](graph-scope-axis-manifest.md)
      - [Authority](authority-axis-manifest.md)
      - [Lens](lens-axis-manifest.md)
      - [Temporality](temporality-axis-manifest.md)
      - [Control Flow](control-flow-axis-manifest.md)
      - [Perspective](perspective-axis-manifest.md)
      - [Functional](functional-axis-manifest.md)
      - [Transitive](transitive-axis-manifest.md)
  - [Actor](actor-manifest.md)
    - [Operator](operator-manifest.md)
    - [AI Agent](ai-agent-manifest.md)
  - [Carrier](carrier-manifest.md)
    - [Filesystem](filesystem-manifest.md)
      - [File](file-manifest.md)
      - [Folder](folder-manifest.md)
    - [Database](database-manifest.md)
      - [Database Record](database-record-manifest.md)
  - [Anechoic Lean eDSL](anechoic-lean-edsl-manifest.md)
    - [Validation](validation-manifest.md)
    - [Pattern Manifest Template](pattern-template-manifest.md)
      - [Manifest Validation Pattern](manifest-validation-pattern-manifest.md)
    - [Property Pattern](property-pattern-manifest.md)
      - [Atom Relation Property Pattern](atom-relation-pattern-manifest.md)
- [Component](component-manifest.md)
- [Component Seed](component-seed-manifest.md)
- [Component Architecture Property Binding](component-architecture-binding.md)
- [Model Property](model-property-manifest.md)
- [Atom](atom-manifest.md)
  - [Specification](spec-atom-manifest.md)
  - [Ticket](ticket-atom-manifest.md)
  - [Project Config](project-config-atom-manifest.md)
  - [Header](atom-header-manifest.md)
    - [Atom Family](atom-header-atom-family-manifest.md)
    - [Atom Family Format](atom-family-format-manifest.md)
    - [Atom ID](atom-header-atom-id-manifest.md)
    - [Concern](atom-header-concern-manifest.md)
      - [Subject](atom-header-concern-subject-manifest.md)
      - [Path](atom-header-concern-path-manifest.md)
      - [Relation](atom-header-concern-relation-manifest.md)
    - [Container](atom-header-container-manifest.md)
    - [Atom Container Format](atom-container-format-manifest.md)
    - [Context](atom-header-context-manifest.md)
      - [Template](atom-header-context-template-manifest.md)
    - [State](atom-header-state-manifest.md)
      - [Status](atom-header-state-status-manifest.md)
      - [Status Instance](atom-status-instance-manifest.md)
        - [Status Group](status-group-manifest.md)
        - [Base Status values](base-status-values-manifest.md)
        - [Specification Status values](specification-status-values-manifest.md)
        - [Ticket Status values](ticket-status-values-manifest.md)
        - [Project Config Status values](project-config-status-values-manifest.md)
      - [Version](atom-header-state-version-manifest.md)
  - [Content](atom-content-manifest.md)
    - [Summary](atom-content-summary-manifest.md)
- [Constraint scopes](constraint-manifests.md)
  - [Instance Constraint](instance-constraint-manifest.md)
    - [Atom Status](atom-status-instance-constraint-manifest.md)
    - [Atom Template](atom-template-instance-constraint-manifest.md)
  - [Population Constraint](population-constraint-manifest.md)
    - [Revision identity](atom-revision-identity-population-constraint-manifest.md)
    - [Current Atom uniqueness](current-atom-population-constraint-manifest.md)
- [Relation Manifests](INDEX.md)
- [Short Relation notations](SHORT-NOTATIONS.md)

## Verify with Lean 4.31.0

The [base module](anechoic_model_base.lean) owns the shared Manifest types, including their fields and value rules. Model definitions import that module. The Relation catalog imports it too.

The verifier checks direct imports and matches each Markdown Lean block to one source location. Sections appear in order as Meaning, Formal Manifest, and Formal Validation. An owned Property uses its parent’s namespace, such as `Atom.Header.id`.

Lean checks required fields and their types. The verifier also refuses additions to a base declaration’s namespace and Model entries that depend on `sorry`.

A concrete Property Manifest contains one canonical Property definition and local constraint proofs. Formats have their own declarations.

Every Manifest template owns its shared Formal Validation. The Manifest Validation Pattern selects the rule for each template, and the verifier applies it automatically. A concrete Manifest can also have validation for its own rules. Shared checks cover Node and Axis declarations, Property paths and cardinality, Relation endpoint declarations, and counterpart direction.

Atom declares one structural validation. The compiler applies it to Atom and every descendant reached by narrowing. Property Manifests declare their own bounds and value rules.

Real Validation states conditions on typed values and instances. The suite checks admitted and refused examples for those conditions.

```sh
sh verify.sh /absolute/path/to/lean
```

Node declarations list root labels. A Property Pattern supplies the names a direct child may use.
Instance Constraints require at least two distinct Properties. Population Constraints apply predicates to lists of instances.

The Model tree is built from compiled Formal Manifests. Parent links and Property ownership determine the tree and its tiers. Concern provides navigation.
The verifier checks every parent, rejects duplicate direct parents and cycles, and can export the checked tree.

```sh
sh verify.sh /absolute/path/to/lean /absolute/path/to/tree.json
```

## Validate an Atom entity and instance

`validate_model_entity` resolves narrowing ancestry, merges applicable nested Property declarations and the supplied Template rules, and checks compatible formats and bounds. It returns a compiled schema for that entity and Template selection.

`validate_entity_instance` checks one normalized instance against that schema. The JSON input is an array of Property occurrences. Each occurrence has the form `[label, values, children]`, where values and children are arrays. Repeated labels remain separate occurrences. Explicit null stays a value. Container values use a kind and identifier pair.

The Lean verification checks the three current Atom families and fixture-supplied Template and descendant rules. Population constraints govern collections separately.
