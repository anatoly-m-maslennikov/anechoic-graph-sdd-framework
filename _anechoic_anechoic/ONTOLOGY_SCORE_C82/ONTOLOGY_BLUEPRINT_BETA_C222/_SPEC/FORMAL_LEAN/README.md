# Ontology Blueprint Beta

The Lean Ontology Engine compiles and validates this Blueprint.

- [Component Manifest AN-S-5420](../../../01_TIER_1_ARCHITECTURE/AN-S-5420-SPEC-COMPONENT_MANIFEST--declare-ontology-blueprint-beta.md)
- [General Manifest Template](general-template-manifest.md)
- [Model Template](model-template-manifest.md)
- [Project Model Type](project-model-type-manifest.md)
- [Project Template](project-template-manifest.md)
- [Anechoic Model](project-model-manifest.md)
- [Anechoic Project](project-manifest.md)
- [Anechoic Canonical Model](model-manifest.md)
  - [Graph](graph-manifest.md)
    - [Node](node-manifest.md)
    - [Relation](relation-manifest.md)
    - [Property](property-manifest.md)
    - [Axis](axis-manifest.md)
      - [Meta Axis](meta-axis-manifest.md)
        - [Obligatoriness](obligatoriness-axis-manifest.md)
      - [Graph Scope](graph-scope-axis-manifest.md)
      - [Source Domain](source-domain-axis-manifest.md)
      - [Target Domain](target-domain-axis-manifest.md)
      - [Authority](authority-axis-manifest.md)
      - [Viewpoint](viewpoint-axis-manifest.md)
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
        - [Executable File](executable-file-model-manifest.md)
          - [Source Code File](source-code-file-model-manifest.md)
          - [Compiled Binary File](compiled-binary-file-model-manifest.md)
        - [Asset File](asset-file-model-manifest.md)
          - [Markdown](markdown-file-model-manifest.md)
            - [Markdown with YAML Front Matter](markdown-yaml-front-matter-model-manifest.md)
            - [Plain Markdown](plain-markdown-model-manifest.md)
          - [YAML](yaml-file-model-manifest.md)
          - [TOML](toml-file-model-manifest.md)
          - [JSON](json-file-model-manifest.md)
          - [NDJSON](ndjson-file-model-manifest.md)
          - [Plain Text](plain-text-file-model-manifest.md)
      - [Folder](folder-manifest.md)
    - [Database](database-manifest.md)
      - [Database Record](database-record-manifest.md)
  - [Anechoic Lean eDSL](anechoic-lean-edsl-manifest.md)
    - [Validation](validation-manifest.md)
    - [Template Scope](template-scope-manifest.md)
    - [Pattern Manifest Template](pattern-template-manifest.md)
      - [Manifest Validation Pattern](manifest-validation-pattern-manifest.md)
    - [Property Pattern](property-pattern-manifest.md)
      - [Atom Relation Property Pattern](atom-relation-pattern-manifest.md)
- [Component](component-manifest.md)
- [API Endpoint](api-endpoint-manifest.md)
- [Component Formal Spec References](component-architecture-binding.md)
- [Git Artifact](git-artifact-model-manifest.md) and [GitHub Artifact](github-artifact-model-manifest.md)
- [Session Context](session-context-model-manifest.md)
- [Event Record](event-record-model-manifest.md) and its [storage declaration](event-record-storage-manifest.md)
- [Atom](atom-manifest.md)
  - [Specification](spec-atom-manifest.md)
    - [Decision](spec-decision-template-manifest.md)
    - [Manifest group](spec-manifest-group-manifest.md)
      - [Component Manifest](spec-component-manifest-template-manifest.md)
      - [Entry Manifest](spec-entry-template-manifest.md)
    - [Solution](spec-solution-template-manifest.md)
    - [Policy](spec-policy-template-manifest.md)
    - [Endpoint Manifest](spec-endpoint-template-manifest.md)
    - [Axiom](spec-axiom-template-manifest.md)
  - [Ticket](ticket-atom-manifest.md)
    - [Filename codes](ticket-filename-code-manifest.md)
    - [Task](ticket-task-template-manifest.md)
      - [Epic](ticket-epic-template-manifest.md)
    - [Issue](ticket-issue-group-manifest.md)
      - [Question](ticket-question-template-manifest.md)
      - [Bug](ticket-bug-template-manifest.md)
      - [Problem](ticket-problem-template-manifest.md)
      - [Opportunity](ticket-opportunity-template-manifest.md)
      - [Risk](ticket-risk-template-manifest.md)
    - [Asset](ticket-asset-group-manifest.md)
      - [Work Report](ticket-work-report-template-manifest.md)
      - [Analysis Report](ticket-analysis-report-template-manifest.md)
      - [Spec Proposal](ticket-spec-proposal-template-manifest.md)
  - [Project Config](project-config-atom-manifest.md)
    - [Workflow](project-workflow-template-manifest.md)
  - [Header](atom-header-manifest.md)
    - [Atom Family](atom-header-atom-family-manifest.md)
    - [Atom Family Format](atom-family-format-manifest.md)
    - [Atom ID](atom-header-atom-id-manifest.md)
    - [Concern](atom-header-concern-manifest.md)
      - [Subject](atom-header-concern-subject-manifest.md)
      - [Path](atom-header-concern-path-manifest.md)
      - [Relation](atom-header-concern-relation-manifest.md)
    - [Context](atom-header-context-manifest.md)
      - [Template](atom-header-context-template-manifest.md)
      - [Specification](atom-context-specification-manifest.md)
        - [Tier](atom-context-specification-tier-manifest.md)
        - [Viewpoint](atom-context-specification-viewpoint-manifest.md)
      - [Ticket](atom-context-ticket-manifest.md)
        - [Label](atom-context-ticket-label-manifest.md)
        - [Priority](atom-context-ticket-priority-manifest.md)
        - [Target](atom-context-ticket-target-manifest.md)
      - [Asset](atom-context-asset-manifest.md)
      - [Project Config](atom-context-project-config-manifest.md)
        - [Viewpoint](atom-context-project-config-viewpoint-manifest.md)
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
- [Lifecycle Manifest base types](lifecycle-manifest-base-manifest.md)
  - [Spec Revision Lifecycle](spec-revision-lifecycle-manifest.md)
  - [Ticket Revision Lifecycle](ticket-revision-lifecycle-manifest.md)
  - [Shared edit and transition rules](atom-revision-lifecycle-rules-manifest.md)
  - [Promotion replacement](atom-revision-replacement-manifest.md)
- [Constraint scopes](constraint-manifests.md)
  - [Instance Constraint](instance-constraint-manifest.md)
    - [Atom Status](atom-status-instance-constraint-manifest.md)
    - [Atom Template](atom-template-instance-constraint-manifest.md)
    - [Atom parent Relations](atom-parent-relations-constraint-manifest.md)
    - [Ticket navigation label](ticket-navigation-label-constraint-manifest.md)
    - [Spec Template container](component-manifest-container-constraint-manifest.md)
    - [Spec Tier and Viewpoint](spec-header-metadata-constraint-manifest.md)
    - [Atom Context Role](atom-context-role-constraint-manifest.md)
    - [Ticket Target](ticket-target-instance-constraint-manifest.md)
  - [Population Constraint](population-constraint-manifest.md)
    - [Revision identity](atom-revision-identity-population-constraint-manifest.md)
    - [Current Atom uniqueness](current-atom-population-constraint-manifest.md)
- [Relation Manifests](INDEX.md)
- [Short Relation notations](SHORT-NOTATIONS.md)

## Verify with Lean 4.31.0

The Metamodel builds in three ordered Components.

1. [Lean Ontology Engine](../../LEAN_ONTOLOGY_ENGINE_C224/_SPEC/FORMAL_LEAN/lean_ontology_engine.lean) owns the Lean declaration primitives and shared validation machinery.
2. [Anechoic Abstract Model](../../ANECHOIC_ABSTRACT_MODEL_C225/_SPEC/FORMAL_LEAN/anechoic_abstract_model.lean) imports the Engine and defines Node, Property, Relation, and Axis.
3. [Anechoic Project Model](../../ANECHOIC_PROJECT_MODEL_C226/_SPEC/FORMAL_LEAN/anechoic_project_model.lean) imports the Abstract Model and defines Model and Manifest forms.

The Blueprint compiles its authored declarations against that chain. The verifier checks the exact imports before using the completed Model to check the foundation's authored Manifests.

The verifier checks direct imports and matches each Formal Manifest declaration to one compiled source location. In the Model and Relation source directories, a Formal Manifest heading identifies a source under any Markdown filename.

Body validation and source extraction use the same fence rules. An owned Property uses its parent’s declaration and namespace, such as `Atom.Header.id`.

Lean checks required fields and their types. The verifier also refuses additions to a base declaration’s namespace and Model entries that depend on `sorry`.

A concrete Property Manifest contains one canonical Property definition. Formats have their own declarations.

The Manifest Validation Pattern selects the shared Model validator for each declaration type. The verifier applies it to every concrete declaration. Shared checks cover Nodes, Axes, Property paths and cardinality, Relation endpoints, and counterpart directions.

The compiler applies one shared structural rule to Atom and every descendant reached by narrowing. Property Manifests declare their own bounds and value rules.

Real Validation states conditions on typed values and instances. The suite checks admitted and refused examples for those conditions.

```sh
python3 verify.py /absolute/path/to/lean
```

Node declarations list root labels. A Property Pattern supplies the names a direct child may use.
Instance Constraints require at least two distinct Properties. Population Constraints apply predicates to lists of instances.

The Model tree is built from compiled Formal Manifests and the Lean template catalog. Parent links and Property ownership determine the tree and its tiers. Concern provides navigation.
The verifier checks every parent, rejects duplicate direct parents and cycles, and can export the checked tree.

A child Manifest can declare containment or parentage between any Model entries. Its direct Model placement uses `/` for containment or the full reverse name `is_parent_of` for parentage. Each local name occurs once in its parent namespace.

For instances, `IS_CONTAINED_BY` links an Atom or Package to a Component on a different Model branch. `IS_CHILD_OF` links an Atom, Component or Package to a parent of its own or a broader type on the same narrowing branch.

An Atom declares one or both SSOT parent Relations in Header.Relations. Each key has one String target. A Component-bound Template requires `IS_CONTAINED_BY`. A Package can have both a parent Package and a Component container.

A Component with a parent uses `IS_CHILD_OF` to name that Component. The Project Structure export shows this link from the parent as `is_parent_of`. Top-level Components appear under the Structure root without an instance parent.

```sh
python3 verify.py /absolute/path/to/lean /absolute/path/to/tree.json
python3 render_model_tree.py /absolute/path/to/tree.json > tree.md
```

The original Relation Manifest declares the Relation instance. A reverse Manifest names the same instance in the opposite direction and derives its endpoints and facts. SSOT Relation names use `UPPER_SNAKE_CASE`. Derived Relation names use `lower_snake_case`, including Derived originals. The verifier compares each direction and its original with `inventory.json`. The Markdown tree shows the reverse name with `<-->`.

Each declared pair lists its possible Source Domain and Target Domain values. Each concrete endpoint has one domain. A Project Config declaration in the effective Model has domain Model. Its carrier Atom is a Structure instance. The JSON keeps the declared level, classifier list, and reference form.

## Export the full tree

From the source checkout, use the Spec Engine's `export_model_tree` command with the Engine Studio Python environment. It runs Lean verification, compiles the current Project Structure, and writes the full tree to stdout as Markdown. The optional JSON file includes the Structure source references and hashes.

```sh
PYTHONPATH="LAYER_4_ENGINE_STUDIO_C14${PYTHONPATH:+:$PYTHONPATH}" \
  python3 -m FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.export_model_tree /absolute/path/to/lean \
  --json-output anechoic-model-tree.json \
  --constraints-output anechoic-model-tree-with-constraints.md > anechoic-model-tree.md
```

Project Structure supplies Component identities and parent links. The Model export records each Node, Property, Relation, and Axis declaration's abstract kind as an instantiation binding. `x///y` reads from the abstract kind to its Project Model declaration. `x$y` still applies to a Model kind and its ordinary instance. The Lean export supplies the Beta Canonical Model and optional Project Model, including the shared identity of each Relation and its reverse.

The tree displays declared Axis assignments in alphabetical order by Axis name. Each Relation direction shows its own Authority. The JSON supplies the Markdown renderer with the declared Relation notation, template labels, and full Axis names and values.

The File suffix Manifests list candidates for [source code](source-code-file-suffixes-manifest.md),
[compiled binaries](compiled-binary-file-suffixes-manifest.md), and [assets](asset-file-suffixes-manifest.md).
The Realization classifiers use admitted File types.

The optional constraints tree shows each declared Property and Axis cardinality, Lean value format, and value cardinality. Lean supplies these fields in the same JSON for both outputs. A Property shown from a Node's label alone is marked `Constraints undeclared`.

## Template scope

Model covers templates for ontology declarations such as Node, Property, Relation, and Axis. Project covers the Project root and the built-in Spec Atom templates. Ticket covers the Task and Issue templates. Project Config uses the same Model-scope templates as Specification. A Project Model uses `model_manifest` with family `project_config`.

Structure Manifest groups Component and Endpoint Manifests. They require `SWE` or a declared SWE subviewpoint. The selector `manifest` selects Model Manifest.

Anechoic Abstract Model (`C225`) governs the seven Entity Manifest templates. Anechoic Project Model (`C226`) governs Model, Constraint, Workflow, and Lifecycle. Lean Ontology Engine (`C224`) governs Validation. Continuant and Occurrent still select Viewpoints. Workflow and Lifecycle use `ONT/OCCURRENT` and Imperative Control Flow. Validation uses `ONT/CONTINUANT` and Imperative Control Flow. The other Model templates use `ONT/CONTINUANT` and Declarative Control Flow. The short Viewpoint aliases remain available.

Property Manifest narrows Property Pattern Manifest. Derived Property Manifest narrows Property Manifest. The governing Component identifies the owner of the canonical template. Each Project supplies its own Atom containers.

### Model to Lean stage 2

The Stage 2 template catalog in `stage2_model.lean` supplies the names, placements, scope, and body sections. It uses the declared parent facts for existing Templates, including the Axiom's Project Model ownership. `stage2_validation.lean` checks headings, formal blocks, revision diagnostic severity, Endpoint signatures, and roots. The same command runs the randomized Stage 2 cases.

In Beta, Ticket Assets use an `A` filename code, for example `AN-A-123@2-draft-WORK_REPORT--summary.md`. Tasks use `T` and Issues use `I`. The code applies to the filename marker. The Current carrier format uses the Atom ID verbatim as the marker and needs a paired migration before it can use this rule.

`stage2_manifest_admission.lean` takes the checked Active Project Manifest roster and its exact dependency refs. It omits invalid Manifests and their dependents and reports the cause for each omission.

`stage2_model_overlay.lean` replaces whole canonical contributions by qualified name. It checks the dependencies of remaining canonical Manifests, omits overrides that break them, and rechecks the affected Project and canonical dependencies.

`stage2_model_name_selection.lean` checks Project prerequisites and selects the earliest compatible set in Project-relative path order. A selected source keeps its exact prerequisites. Each duplicate warning identifies the selected and skipped sources.

`stage2_model_publication.lean` checks the startup Model selection and build outcome against the running canonical Model. It takes the combined Model validation result from the compiler and preserves the Manifest warnings in the build decision.

The compiled overlay suite verifies removed and incompatible declarations with isolated Lean module builds. It also checks that two individually compiled Manifests cannot publish when their combined compilation fails.

`stage2_project_model_build.lean` checks the complete Active roster, sends each eligible Formal Manifest to the compiler, and validates the combined overlay before deciding whether it can publish. The source reader and compiler supply the input identities and compilation results.

The tree has two required roots, **Anechoic Canonical Model** and `<Project name> Structure`. The optional `<Project name> Model` root appears when the Project declares a Model. Root IDs and kinds are stable.

The Markdown Manifests use the Stage 2 body format. The evidence catalogs at `manifest-evidence.json` and `relations/manifest-evidence.json` identify each source template and the boundaries of its compiled declarations. Lean compiles the regression proofs independently of these catalogs.

## Validate an Atom entity and instance

`validate_model_entity` takes a Model entity. It checks the full narrowing chain and selected Template, then compiles the effective schema. A nested Property must have an owner in its own scope or upstream. The compiler checks Property declarations, value formats, occurrence cardinality, value cardinality, and applicable rules.

`validate_entity_instance` takes the Model entity and a normalized instance. It compiles and validates the full Model entity first, then checks the instance against the compiled schema.

The JSON input is an array of Property occurrences. Each occurrence has the form `[label, values, children]`, where values and children are arrays. Repeated labels remain separate occurrences. Explicit null stays a value. For example, `["IS_CONTAINED_BY", ["C1"], []]` inside Header.Relations identifies the Component container.

The optional `resolve_parent_kind` argument resolves each parent reference to its Model classifier. With this argument, validation requires every supplied parent reference to resolve and checks both endpoint types against the compiled narrowing facts. Without it, validation checks the local Atom and reference forms.

When inherited value rules constrain the same required value, the compiler checks one value against every rule. It can use a declared list value, a predicate witness, or an explicit Model witness. The instance validator checks authored data and rejects Derived Properties.

The Model entity can supply typed Instance Constraints compiled with `compile_instance_rule`. An applicable rule can reference only Properties declared in its own scope or upstream. The compiler checks a whole-instance witness against the effective schema and all applicable Instance Constraints together.

Lean checks each declared Template selector, including Decision as the Spec default and Issue as a Ticket Template. Task and Issue labels are open String values. Project Config uses the Template declarations in its compiled Model. Population constraints govern collections separately.


## Generated validation checks

`verify.py` runs the seeded generator against the compiled Model. The generator builds Property manifests and Atom occurrences and assigns each case an expected result before calling a validator. It keeps missing Model declarations in an uncovered category. The suite reports a mismatch when a validator accepts an invalid case, rejects a valid case, or rejects for a different reason.

Each run draws a fresh seed from the operating system and reports it. Set `ANECHOIC_VALIDATION_SEED` to replay a run or `ANECHOIC_VALIDATION_ROUNDS` to change the default of four rounds per available Atom kind. Set `ANECHOIC_VALIDATION_CORPUS` to an absolute path to save the seed, declarations, inputs, and expectations before scoring.
