# Ontology Blueprint Beta

The Lean Ontology Engine compiles and validates this Blueprint.
The authored Manifests are [Beta Draft Atoms](../../01_draft/). This directory
contains the Lean package and the source bindings used to verify those Atoms.

- [Component Manifest AN-S-5420](../../../01_TIER_1_ARCHITECTURE/AN-S-5420-SPEC-COMPONENT_MANIFEST--declare-ontology-blueprint-beta.md)
- [General Manifest Template](../../01_draft/AN-S-5530@1-draft-CONT-MODEL_MANIFEST--general-manifest-template.md)
- [Model Template](../../01_draft/AN-S-5660@1-draft-CONT-MODEL_MANIFEST--model-template-manifest.md)
- [Project Model Type](../../01_draft/AN-S-5681@1-draft-CONT-MODEL_MANIFEST--project-model-type-manifest.md)
- [Project Template](../../01_draft/AN-S-5683@1-draft-CONT-MODEL_MANIFEST--project-template-manifest.md)
- [Anechoic Model](../../01_draft/AN-S-5680@1-draft-CONT-MODEL_MANIFEST--anechoic-model-manifest.md)
- [Anechoic Project](../../01_draft/AN-S-5679@1-draft-CONT-MODEL_MANIFEST--anechoic-project-manifest.md)
- [Anechoic Canonical Model](../../01_draft/AN-S-5658@1-draft-CONT-MODEL_MANIFEST--anechoic-canonical-model-manifest.md)
  - [Graph](../../01_draft/AN-S-5647@1-draft-CONT-MODEL_MANIFEST--graph-manifest.md)
    - [Node](../../01_draft/AN-S-5664@1-draft-CONT-MODEL_MANIFEST--node-manifest.md)
    - [Relation](../../01_draft/AN-S-5694@1-draft-CONT-MODEL_MANIFEST--relation-manifest.md)
    - [Property](../../01_draft/AN-S-5686@1-draft-CONT-MODEL_MANIFEST--property-manifest.md)
    - [Axis](../../01_draft/AN-S-5487@1-draft-CONT-MODEL_MANIFEST--axis-manifest.md)
      - [Meta Axis](../../01_draft/AN-S-5657@1-draft-CONT-MODEL_MANIFEST--meta-axis-manifest.md)
        - [Obligatoriness](../../01_draft/AN-S-5665@1-draft-CONT-AXIS_MANIFEST--obligatoriness-axis-manifest.md)
      - [Graph Scope](../../01_draft/AN-S-5648@1-draft-CONT-AXIS_MANIFEST--graph-scope-axis-manifest.md)
      - [Source Domain](../../01_draft/AN-S-5706@1-draft-CONT-AXIS_MANIFEST--source-domain-axis-manifest.md)
      - [Target Domain](../../01_draft/AN-S-5723@1-draft-CONT-AXIS_MANIFEST--target-domain-axis-manifest.md)
      - [Authority](../../01_draft/AN-S-5486@1-draft-CONT-AXIS_MANIFEST--authority-axis-manifest.md)
      - [Viewpoint](../../01_draft/AN-S-5753@1-draft-CONT-AXIS_MANIFEST--viewpoint-axis-manifest.md)
      - [Temporality](../../01_draft/AN-S-5725@1-draft-CONT-AXIS_MANIFEST--temporality-axis-manifest.md)
      - [Control Flow](../../01_draft/AN-S-5512@1-draft-CONT-AXIS_MANIFEST--control-flow-axis-manifest.md)
      - [Perspective](../../01_draft/AN-S-5670@1-draft-CONT-AXIS_MANIFEST--perspective-axis-manifest.md)
      - [Functional](../../01_draft/AN-S-5529@1-draft-CONT-AXIS_MANIFEST--functional-axis-manifest.md)
      - [Transitive](../../01_draft/AN-S-5747@1-draft-CONT-AXIS_MANIFEST--transitive-axis-manifest.md)
  - [Actor](../../01_draft/AN-S-5427@1-draft-CONT-MODEL_MANIFEST--actor-manifest.md)
    - [Operator](../../01_draft/AN-S-5666@1-draft-CONT-MODEL_MANIFEST--operator-manifest.md)
    - [AI Agent](../../01_draft/AN-S-5430@1-draft-CONT-MODEL_MANIFEST--ai-agent-manifest.md)
  - [Carrier](../../01_draft/AN-S-5489@1-draft-CONT-MODEL_MANIFEST--carrier-manifest.md)
    - [Filesystem](../../01_draft/AN-S-5527@1-draft-CONT-MODEL_MANIFEST--filesystem-manifest.md)
      - [File](../../01_draft/AN-S-5526@1-draft-CONT-MODEL_MANIFEST--file-manifest.md)
        - [Executable File](../../01_draft/AN-S-5525@1-draft-CONT-NODE_MANIFEST--executable-file-model-manifest.md)
          - [Source Code File](../../01_draft/AN-S-5704@1-draft-CONT-NODE_MANIFEST--source-code-file-model-manifest.md)
          - [Compiled Binary File](../../01_draft/AN-S-5490@1-draft-CONT-NODE_MANIFEST--compiled-binary-file-model-manifest.md)
        - [Asset File](../../01_draft/AN-S-5434@1-draft-CONT-NODE_MANIFEST--asset-file-model-manifest.md)
          - [Markdown](../../01_draft/AN-S-5655@1-draft-CONT-NODE_MANIFEST--markdown-model-manifest.md)
            - [Markdown with YAML Front Matter](../../01_draft/AN-S-5656@1-draft-CONT-NODE_MANIFEST--markdown-with-yaml-front-matter-model-manifest.md)
            - [Plain Markdown](../../01_draft/AN-S-5671@1-draft-CONT-NODE_MANIFEST--plain-markdown-model-manifest.md)
          - [YAML](../../01_draft/AN-S-5755@1-draft-CONT-NODE_MANIFEST--yaml-model-manifest.md)
          - [TOML](../../01_draft/AN-S-5746@1-draft-CONT-NODE_MANIFEST--toml-model-manifest.md)
          - [JSON](../../01_draft/AN-S-5652@1-draft-CONT-NODE_MANIFEST--json-model-manifest.md)
          - [NDJSON](../../01_draft/AN-S-5663@1-draft-CONT-NODE_MANIFEST--ndjson-model-manifest.md)
          - [Plain Text](../../01_draft/AN-S-5672@1-draft-CONT-NODE_MANIFEST--plain-text-model-manifest.md)
      - [Folder](../../01_draft/AN-S-5528@1-draft-CONT-MODEL_MANIFEST--folder-manifest.md)
    - [Database](../../01_draft/AN-S-5515@1-draft-CONT-MODEL_MANIFEST--database-manifest.md)
      - [Database Record](../../01_draft/AN-S-5516@1-draft-CONT-MODEL_MANIFEST--database-record-manifest.md)
  - [Anechoic Lean eDSL](../../01_draft/AN-S-5431@1-draft-CONT-MODEL_MANIFEST--anechoic-lean-edsl-manifest.md)
    - [Validation](../../01_draft/AN-S-5752@1-draft-CONT-VALIDATION_MANIFEST--validation-manifest.md)
    - [Template Scope](../../01_draft/AN-S-5724@1-draft-CONT-MODEL_MANIFEST--template-scope-manifest.md)
    - [Pattern Manifest Template](../../01_draft/AN-S-5668@1-draft-CONT-MODEL_MANIFEST--pattern-manifest-template.md)
      - [Manifest Validation Pattern](../../01_draft/AN-S-5654@1-draft-CONT-MODEL_MANIFEST--manifest-validation-pattern-manifest.md)
    - [Property Pattern](../../01_draft/AN-S-5688@1-draft-CONT-MODEL_MANIFEST--property-pattern-manifest.md)
      - [Atom Relation Property Pattern](../../01_draft/AN-S-5475@1-draft-CONT-PROPERTY_PATTERN_MANIFEST--atom-relation-property-pattern-manifest.md)
- [Component](../../01_draft/AN-S-5500@1-draft-CONT-NODE_MANIFEST--component-manifest.md)
- [API Endpoint](../../01_draft/AN-S-5432@1-draft-CONT-MODEL_MANIFEST--api-endpoint.md)
- [Component Formal Spec References](../../01_draft/AN-S-5492@1-draft-CONT-MODEL_MANIFEST--component-formal-spec-references.md)
- [Git Artifact](../../01_draft/AN-S-5532@1-draft-CONT-NODE_MANIFEST--git-artifact-model-manifest.md) and [GitHub Artifact](../../01_draft/AN-S-5577@1-draft-CONT-NODE_MANIFEST--github-artifact-model-manifest.md)
- [Session Context](../../01_draft/AN-S-5701@1-draft-CONT-NODE_MANIFEST--session-context-model-manifest.md)
- [Event Record](../../01_draft/AN-S-5523@1-draft-CONT-NODE_MANIFEST--event-record-model-manifest.md) and its [storage declaration](../../01_draft/AN-S-5524@1-draft-CONT-MODEL_MANIFEST--event-record-storage-manifest.md)
- [Atom](../../01_draft/AN-S-5473@1-draft-CONT-NODE_MANIFEST--atom-manifest.md)
  - [Specification](../../01_draft/AN-S-5707@1-draft-CONT-MODEL_MANIFEST--specification-atom-manifest.md)
    - [Decision](../../01_draft/AN-S-5710@1-draft-CONT-MODEL_MANIFEST--decision-template-manifest.md)
    - [Manifest group](../../01_draft/AN-S-5714@1-draft-CONT-MODEL_MANIFEST--specification-manifest-group-manifest.md)
      - [Component Manifest](../../01_draft/AN-S-5709@1-draft-CONT-MODEL_MANIFEST--component-manifest-template-manifest.md)
      - [Entry Manifest](../../01_draft/AN-S-5712@1-draft-CONT-MODEL_MANIFEST--entry-manifest-template-manifest.md)
    - [Solution](../../01_draft/AN-S-5718@1-draft-CONT-MODEL_MANIFEST--solution-template-manifest.md)
    - [Policy](../../01_draft/AN-S-5715@1-draft-CONT-MODEL_MANIFEST--policy-template-manifest.md)
    - [Endpoint Manifest](../../01_draft/AN-S-5711@1-draft-CONT-MODEL_MANIFEST--endpoint-manifest-template.md)
    - [Axiom](../../01_draft/AN-S-5708@1-draft-CONT-MODEL_MANIFEST--axiom-template-manifest.md)
  - [Ticket](../../01_draft/AN-S-5730@1-draft-CONT-MODEL_MANIFEST--ticket-atom-manifest.md)
    - [Filename codes](../../01_draft/AN-S-5733@1-draft-CONT-MODEL_MANIFEST--ticket-filename-code-manifest.md)
    - [Task](../../01_draft/AN-S-5744@1-draft-CONT-MODEL_MANIFEST--task-template-manifest.md)
      - [Epic](../../01_draft/AN-S-5732@1-draft-CONT-MODEL_MANIFEST--epic-template-manifest.md)
    - [Issue](../../01_draft/AN-S-5734@1-draft-CONT-MODEL_MANIFEST--ticket-issue-group-manifest.md)
      - [Question](../../01_draft/AN-S-5738@1-draft-CONT-MODEL_MANIFEST--question-template-manifest.md)
      - [Bug](../../01_draft/AN-S-5731@1-draft-CONT-MODEL_MANIFEST--bug-template-manifest.md)
      - [Problem](../../01_draft/AN-S-5737@1-draft-CONT-MODEL_MANIFEST--problem-template-manifest.md)
      - [Opportunity](../../01_draft/AN-S-5736@1-draft-CONT-MODEL_MANIFEST--opportunity-template-manifest.md)
      - [Risk](../../01_draft/AN-S-5740@1-draft-CONT-MODEL_MANIFEST--risk-template-manifest.md)
    - [Asset](../../01_draft/AN-S-5729@1-draft-CONT-MODEL_MANIFEST--ticket-asset-group-manifest.md)
      - [Work Report](../../01_draft/AN-S-5745@1-draft-CONT-MODEL_MANIFEST--work-report-template-manifest.md)
      - [Analysis Report](../../01_draft/AN-S-5728@1-draft-CONT-MODEL_MANIFEST--analysis-report-template-manifest.md)
      - [Spec Proposal](../../01_draft/AN-S-5741@1-draft-CONT-MODEL_MANIFEST--spec-proposal-template-manifest.md)
  - [Project Config](../../01_draft/AN-S-5677@1-draft-CONT-MODEL_MANIFEST--project-config-atom-manifest.md)
    - [Workflow](../../01_draft/AN-S-5684@1-draft-CONT-MODEL_MANIFEST--workflow-template-manifest.md)
  - [Header](../../01_draft/AN-S-5469@1-draft-CONT-PROPERTY_MANIFEST--atom-header-manifest.md)
    - [Atom Family](../../01_draft/AN-S-5459@1-draft-CONT-PROPERTY_MANIFEST--atom-header-atom-family-manifest.md)
    - [Atom Family Format](../../01_draft/AN-S-5458@1-draft-CONT-MODEL_MANIFEST--atom-family-format.md)
    - [Atom ID](../../01_draft/AN-S-5460@1-draft-CONT-PROPERTY_MANIFEST--atom-header-atom-id-manifest.md)
    - [Concern](../../01_draft/AN-S-5461@1-draft-CONT-PROPERTY_MANIFEST--atom-header-concern-manifest.md)
      - [Subject](../../01_draft/AN-S-5464@1-draft-CONT-PROPERTY_MANIFEST--atom-header-concern-subject-manifest.md)
      - [Path](../../01_draft/AN-S-5462@1-draft-CONT-PROPERTY_MANIFEST--atom-header-concern-path-manifest.md)
      - [Relation](../../01_draft/AN-S-5463@1-draft-CONT-PROPERTY_MANIFEST--atom-header-concern-relation-manifest.md)
    - [Context](../../01_draft/AN-S-5465@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-manifest.md)
      - [Template](../../01_draft/AN-S-5466@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-template-manifest.md)
      - [Specification](../../01_draft/AN-S-5444@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-specification-manifest.md)
        - [Tier](../../01_draft/AN-S-5445@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-specification-tier-manifest.md)
        - [Viewpoint](../../01_draft/AN-S-5446@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-specification-viewpoint-manifest.md)
      - [Ticket](../../01_draft/AN-S-5448@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-ticket-manifest.md)
        - [Label](../../01_draft/AN-S-5447@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-ticket-label-manifest.md)
        - [Priority](../../01_draft/AN-S-5449@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-ticket-priority-manifest.md)
        - [Target](../../01_draft/AN-S-5452@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-ticket-target-manifest.md)
      - [Asset](../../01_draft/AN-S-5440@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-asset-manifest.md)
      - [Project Config](../../01_draft/AN-S-5441@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-project-config-manifest.md)
        - [Viewpoint](../../01_draft/AN-S-5442@1-draft-CONT-PROPERTY_MANIFEST--atom-header-context-project-config-viewpoint-manifest.md)
    - [State](../../01_draft/AN-S-5470@1-draft-CONT-PROPERTY_MANIFEST--atom-header-state-manifest.md)
      - [Status](../../01_draft/AN-S-5471@1-draft-CONT-PROPERTY_MANIFEST--atom-header-state-status-manifest.md)
      - [Status Instance](../../01_draft/AN-S-5481@1-draft-CONT-MODEL_MANIFEST--atom-status-instance.md)
        - [Status Group](../../01_draft/AN-S-5721@1-draft-CONT-MODEL_MANIFEST--status-group-manifest.md)
        - [Base Status values](../../01_draft/AN-S-5488@1-draft-CONT-MODEL_MANIFEST--base-status-values-manifest.md)
        - [Specification Status values](../../01_draft/AN-S-5719@1-draft-CONT-MODEL_MANIFEST--specification-status-values-manifest.md)
        - [Ticket Status values](../../01_draft/AN-S-5742@1-draft-CONT-MODEL_MANIFEST--ticket-status-values-manifest.md)
        - [Project Config Status values](../../01_draft/AN-S-5678@1-draft-CONT-MODEL_MANIFEST--project-config-status-values-manifest.md)
      - [Version](../../01_draft/AN-S-5472@1-draft-CONT-PROPERTY_MANIFEST--atom-header-state-version-manifest.md)
  - [Content](../../01_draft/AN-S-5438@1-draft-CONT-PROPERTY_MANIFEST--atom-content-manifest.md)
    - [Summary](../../01_draft/AN-S-5439@1-draft-CONT-PROPERTY_MANIFEST--atom-content-summary-manifest.md)
- [Lifecycle Manifest base types](../../01_draft/AN-S-5653@1-draft-CONT-MODEL_MANIFEST--lifecycle-manifest-base-types.md)
  - [Spec Revision Lifecycle](../../01_draft/AN-S-5717@1-draft-OCCU-LIFECYCLE_MANIFEST--spec-revision-lifecycle-manifest.md)
  - [Ticket Revision Lifecycle](../../01_draft/AN-S-5739@1-draft-OCCU-LIFECYCLE_MANIFEST--ticket-revision-lifecycle-manifest.md)
  - [Shared edit and transition rules](../../01_draft/AN-S-5477@1-draft-CONT-MODEL_MANIFEST--atom-revision-lifecycle-rules.md)
  - [Promotion replacement](../../01_draft/AN-S-5479@1-draft-CONT-MODEL_MANIFEST--atom-revision-replacement.md)
- [Constraint scopes](../../01_draft/AN-S-5510@1-draft-CONT-MODEL_MANIFEST--constraint-manifests.md)
  - [Instance Constraint](../../01_draft/AN-S-5649@1-draft-CONT-CONSTRAINT_MANIFEST--instance-constraint-manifest.md)
    - [Atom Status](../../01_draft/AN-S-5480@1-draft-CONT-CONSTRAINT_MANIFEST--atom-status-instance-constraint-manifest.md)
    - [Atom Template](../../01_draft/AN-S-5484@1-draft-CONT-CONSTRAINT_MANIFEST--atom-template-instance-constraint-manifest.md)
    - [Atom parent Relations](../../01_draft/AN-S-5474@1-draft-CONT-CONSTRAINT_MANIFEST--atom-parent-relations-instance-constraint-manifest.md)
    - [Ticket navigation label](../../01_draft/AN-S-5735@1-draft-CONT-CONSTRAINT_MANIFEST--ticket-navigation-label-instance-constraint-manifest.md)
    - [Spec Template container](../../01_draft/AN-S-5499@1-draft-CONT-CONSTRAINT_MANIFEST--component-manifest-container-instance-constraint-manifest.md)
    - [Spec Tier and Viewpoint](../../01_draft/AN-S-5713@1-draft-CONT-CONSTRAINT_MANIFEST--specification-tier-and-viewpoint-instance-constraint-manifest.md)
    - [Atom Context Role](../../01_draft/AN-S-5443@1-draft-CONT-CONSTRAINT_MANIFEST--atom-context-role-constraint-manifest.md)
    - [Ticket Target](../../01_draft/AN-S-5743@1-draft-CONT-CONSTRAINT_MANIFEST--ticket-target-constraint-manifest.md)
  - [Population Constraint](../../01_draft/AN-S-5674@1-draft-CONT-CONSTRAINT_MANIFEST--population-constraint-manifest.md)
    - [Revision identity](../../01_draft/AN-S-5476@1-draft-CONT-CONSTRAINT_MANIFEST--atom-revision-identity-population-constraint-manifest.md)
    - [Current Atom uniqueness](../../01_draft/AN-S-5514@1-draft-CONT-CONSTRAINT_MANIFEST--current-atom-population-constraint-manifest.md)
- [Relation Manifests](INDEX.md)
- [Short Relation notations](SHORT-NOTATIONS.md)

## Verify with Lean 4.31.0

The Metamodel builds in three ordered Components.

1. [Lean eDSL](../../LAYER_1_LEAN_EDSL_C224/_SPEC/FORMAL_LEAN/lean_edsl.lean) owns the Lean declaration primitives and shared validation machinery.
2. [Anechoic Abstract Model](../../LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225/_SPEC/FORMAL_LEAN/anechoic_abstract_model.lean) imports the eDSL and defines Node, Property, Relation, and Axis.
3. [Anechoic Project Model](../../LAYER_3_ANECHOIC_PROJECT_MODEL_C226/_SPEC/FORMAL_LEAN/anechoic_project_model.lean) imports the Abstract Model and defines Model and Manifest forms.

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

The File suffix Manifests list candidates for [source code](../../01_draft/AN-S-5705@1-draft-CONT-MODEL_MANIFEST--source-code-file-suffixes-manifest.md),
[compiled binaries](../../01_draft/AN-S-5491@1-draft-CONT-MODEL_MANIFEST--compiled-binary-file-suffixes-manifest.md), and [assets](../../01_draft/AN-S-5435@1-draft-CONT-MODEL_MANIFEST--asset-file-suffixes-manifest.md).
The Realization classifiers use admitted File types.

The optional constraints tree shows each declared Property and Axis cardinality, Lean value format, and value cardinality. Lean supplies these fields in the same JSON for both outputs. A Property shown from a Node's label alone is marked `Constraints undeclared`.

## Template scope

Model covers templates for ontology declarations such as Node, Property, Relation, and Axis. Project covers the Project root and the built-in Spec Atom templates. Ticket covers the Task and Issue templates. Project Config uses the same Model-scope templates as Specification. A Project Model uses `model_manifest` with family `project_config`.

Structure Manifest groups Component and Endpoint Manifests. They require `SWE` or a declared SWE subviewpoint. The selector `manifest` selects Model Manifest.

Anechoic Abstract Model (`C225`) governs the seven Entity Manifest templates. Anechoic Project Model (`C226`) governs Model, Constraint, Workflow, and Lifecycle. Lean eDSL (`C224`) governs Validation. Continuant and Occurrent still select Viewpoints. Workflow and Lifecycle use `ONT/OCCURRENT` and Imperative Control Flow. Validation uses `ONT/CONTINUANT` and Imperative Control Flow. The other Model templates use `ONT/CONTINUANT` and Declarative Control Flow. The short Viewpoint aliases remain available.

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
