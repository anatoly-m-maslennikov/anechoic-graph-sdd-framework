---
atom_family: SPEC
atom_id: AN-S-2765
container:
  component: C9
tier: 4
context:
  viewpoint: QA
state:
  status: "archived"
  version: 55
  updated_at: "2026-11-25T19:50:48.771396+00:00"
---
## Summary

Canonical relation validity

## Claim

### Prose Claim


- admit **`=1`** valid example of each selected known Relation Type under its defining Claim; evaluate any applicable Entity Definition constraints without inventing a default.
- reject an unknown Relation Type; report missing or conflicting Rule evidence as unresolved only when an existing source contract requires that evidence, without treating every known Type as requiring a new Rule.
- reject a Relation that violates endpoint or cardinality constraints in an applicable Graph Rule; do not choose default-allow/default-deny when such evidence is absent.
- resolve **every** target **to** **`=1`** addressable identity under its relation rules; reject missing **or** ambiguous targets.
- accept the Archived predecessor identified by a IS_REPLACEMENT_FOR base Atom ID; reject a non-Active RMED target of another direct Relation authored by an Active RMED Atom; read target Status from its own Markdown frontmatter under CA-D-483 **and** check lifecycle placement under CA-D-466. this Active-target restriction applies **only** **when** the source is Active **and** both source **and** target have Content Role **in** (Requirement, Method, Evaluation, Delivery). a source **or** target outside that boundary **must not** fail because of this restriction alone; its own applicable Relation constraints still apply.
- accept `A BLOCKS B` with Done Plan `A`; confirm that Backlog, Active, Canceled, **or** Archived blockers do **not** satisfy the Done start gate for `B`.
- confirm that an Archived target remains addressable as history **without** becoming Active authority.
- confirm that **every** independently authored direct Relation is persisted **only** **in** its registered declaration Carrier **and** that **every** inverse remains derived; validate a computed Relation against its admitted derivation authority **and** input facts **without** requiring an invented source declaration.
- confirm that completed replacement and absorption transitions retain explicit predecessor and successor identities in Journal events.
- accept IS_REPLACEMENT_FOR stored on the replacement Atom, with one or more base Atom ID targets, including one successor for multiple predecessors.
- accept proposed links from Drafts to Current predecessors and retained links to the same predecessor Atom IDs after archival; distinguish proposed replacement from completed replacement.
- reject malformed, missing or ambiguous predecessor Atom IDs; enforce base-ID-only target encoding for every Header.Relations child, including IS_REPLACEMENT_FOR.
- confirm that reverse navigation reads the same stored fact without a second authored predecessor-side Relation.
- accept valid uses of one shared Relation Type in multiple graph contexts while preserving each context's applicable governing constraint evidence and existing admission semantics; do not invent a new per-context Rule.
- reject a missing or conflicting defining Relation Type Claim under CA-R-806; report missing or conflicting governing constraint evidence only where an existing source contract requires it, without creating a new per-Type Rule gate.
- evaluate the same Relation Type in different graph contexts against any applicable governing constraint evidence and existing admission semantics; an external endpoint or source reference does not itself create a native edge, and no default is invented when Rule evidence is absent.
- reject an invalid source class **and** an invalid target class independently while retaining the applicable governing constraint context and other constraints.
- reject duplicate or conflicting definitions of one project-unique Relation Type name; resolve the shared Type by its canonical name and defining Claim rather than by a graph-qualified copy.
- reject instance-specific redefinitions of a project-shared Relation Type or of a governing constraint's admission semantics.
- accept a source-traceable reference **or** derived graph view of a Relation fact; reject another independently maintained source declaration of the same fact **or** admission of a foreign Relation Type as native through that view.
- when a non-authoritative registry Projection is compiled, require it to preserve defining source traceability, canonical name, meaning and any declared direction/inverse/derivation/transitivity **without** inventing Type metadata or copying Entity Definition constraints into it.

- accept an admitted native Relation between nodes **in** the same secondary graph.
- accept an admitted typed reference **to** another secondary graph **or** its node while preserving endpoint identity **and** graph context.
- accept an admitted typed reference **to** a source Atom **without** making that Atom a native Term **or** other wrongly classified node.
- reject a cross-graph endpoint that violates an applicable Graph Rule's class **or** graph-context constraint, **even** **when** both endpoints exist; retain missing constraint evidence as unresolved without choosing default allow or default deny.
- reject loss of any applicable governing constraint context, silent foreign-node import, **or** a projected Relation treated as independently authored authority; absence of a newly invented Rule is not itself a failure.
- accept a source-traceable derived Relation **without** its own direct source declaration **only** **when** the governing Relation authority admits that derivation; reject its use **to** bypass an explicit-declaration requirement.


**every** known Relation Type accepts valid examples under its defining Claim; any applicable Entity Definition constraint supplies additional source/target, cardinality, lifecycle, or other constraints. reject unknown Types and violations of explicit applicable constraints, while retaining missing or conflicting constraint evidence as unresolved without choosing default allow or default deny.

## Details

### Acceptance criteria

**all** valid fixtures pass **and** **every** invalid fixture fails with the exact Relation Type, governing constraint context, metadata conflict, source declaration, endpoint, lifecycle restriction, **or** declaration Carrier identified.

### Failure disposition

record a Concern naming the affected Relation Type **and** violated authority **and** stop relation-schema readiness.
