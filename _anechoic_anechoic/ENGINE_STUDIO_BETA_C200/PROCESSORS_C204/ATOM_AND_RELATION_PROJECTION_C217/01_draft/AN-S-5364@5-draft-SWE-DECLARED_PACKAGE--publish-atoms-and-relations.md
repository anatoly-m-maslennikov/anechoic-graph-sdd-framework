---
atom_family: SPEC
atom_id: AN-S-5364
container:
  component: C217
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 5
  updated_at: '2026-12-23T11:17:20Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5364@4
  - AN-S-5364@3
---

## Summary

publish_atoms_and_relations

## Purpose

Publish the validated Atom projection from staged carriers in DuckDB.

For the first live slice, read the Canonical Model and bootstrap Templates
installed from the verified image payload. Consume the exact retained C211
foreground staging generation and its receipt. A newer staging commit does
not substitute for that generation. Native read-only access obtains the
candidate rows and installed basis. Run the compiled C213 instance validator
from the image's paired package against those candidates; do not run the Model
builder. Bind exactly one outcome per candidate to the staged input and Model
and Template basis. In the native C217 publication transaction, recheck the
same basis, retained attempt, candidate contents and complete outcome coverage
before publishing parsed Atoms, Relations, issues, `mrt_atoms`, and
`mrt_current_hashes`. Reject stale or mismatched inputs without publication.
DuckDB does not reimplement the instance rules. The published Active Project
Declarations are inputs to the later Canon builds. Shared ontology Manifests
belong to the installed Model basis, not the Project declaration input roster.
This endpoint does not run Canon builders itself.

The first live slice supports only the bootstrap `decision` and
`model_declaration` templates and the fixtures' direct component containment
(`IS_CONTAINED_BY`). Validate the admitted header and required sections against
the installed basis, and resolve containment against a pinned fixture
component identity. Preserve a Model Declaration's authored
`Formal Declaration` section for C213; C217 does not execute it. A supported rule's
invalid carrier yields a parse issue and is excluded from published Atoms.
An unsupported applicable rule blocks publication and readiness; do not
publish partial results as success. The synthetic preparation-row fixture
does not establish live validation.

In the exact-root native Project, resolve a Decision's containment against
its retained Project and Component identities. The standalone pinned fixture
Component is not an authority for a Decision created by a lifecycle tool.
Validate and publish a Decision's admitted lifecycle status without executing
its authored content; retain parse issues according to the existing rules.

For regular Canon input, extend the admitted Project projection to
`project_declaration`, `component_declaration`, `declared_package`, and
`import_declaration` and retain authored `solution` carriers. Preserve each
canonical template identity, carrier revision, and the exact admitted formal
sections, including Formal Solution wherever allowed. Only normalize the
historical Project template spelling after admission of its origin and
applicable layout; do not reinterpret a legacy combined Contract as a current
split Access and Contract. Resolve admitted containment from the retained
Project identities, not the bootstrap fixture component. For the real chain,
require one separately admitted tier −1 root Project Declaration with a
parentless Identity, and resolve each retained Component through that root.
For this Project the chain is C00 → C14 → C200. The root carrier can live
outside the control directory: C201 must admit its exact path into C211's
retained generation, without making the repository an unrestricted source
root. C217 must not rediscover it by filename or substitute a later revision.
Publish no successful regular projection for a missing, duplicate, foreign, or
parented root, or for a duplicate, cyclic or disconnected Component Identity.
Require the authored Component parent to equal the header's containment target;
resolve Declared Package and Solution ownership through the retained roster.
Read only the admitted literal identity layouts without evaluating authored
Lean. `IS_REPLACEMENT_FOR` is historical revision metadata, not a parent
edge. Keep the bootstrap refusal boundary for unsupported layouts or Relations.
Physical publication may read authored sections directly from the retained SQL
rows after comparing those rows to the validated input; do not duplicate all
section bodies in the transaction payload or silently skip the comparison.

For the Beta live-Project release gate, verify the full retained candidate
roster, not a subset of literal identity fixtures. In particular, admit
`table_ddl` carriers such as `AN-S-5853` through their checked installed
Template and population rules; retaining the authored SQL does not grant
execution authority. Preserve the typed Identity sections needed by C214
as authored, with exact checked hashes. A candidate not admitted by the
installed Model must not gain admission through special-casing an Atom ID or
silently dropping it. Retain each original archived carrier and report its
validation issue without requiring migration for this release. Keep retained
Tickets in coverage but outside the Specification and Project Config
publication. Neither case substitutes for a required Active declaration.
Require full real-inventory coverage and a complete C217 commit on this Project
before testing C214.

For a regular C211 successor on the unchanged bootstrap basis, require the
Runtime-held preceding C217 commit and its writer. The retained C211 batch
must name that publication's staging generation as its predecessor.
Reconcile the complete retained snapshot, updating the existing MRT rows
and replacing C217's derived rows and issues in one transaction. The
current hash view stays attached to the same table. Advance only on the
matching reply. This mode does not reopen a prior Runtime or change Model
basis.

After the Runtime confirms C213 on that basis, C217 may reconcile the
already-published retained generation without a new C211 commit. Bind the
refresh invocation to the Runtime-held prior C217 publication and the
confirmed C213 writer, storage, server, and Model basis. Apply the same
exact-row guards and transaction settlement rules. C214 and C215 must not
start before the matching C217 refresh receipt. C201 must not announce
Ready during the handoff.

For a changed effective Project Model, require the confirmed C213 commit to
name the preceding Model basis it replaced. It must bind to the same Project,
Runtime, instance, storage and native server. Hold the preceding C217
publication and use its exact retained generation; a new C211 generation
cannot change basis. Verify the compiled C213 validator and compare the
committed Model and resolved Templates before computing publication. An
ordinary ingest cannot swap Model basis. Refresh all retained Atoms on the
changed basis before Structure, Architecture or C218 consumes the projection.
Derive the target definition from the complete effective Model and resolved
Templates. If the installed definition matches, reconcile; if it differs
and the changed-basis receipt is valid, use the explicit schema-replacement
operation. Guard the installed definition inside the write, replace the
owned table and dependent hash view in the same transaction, and reproject
all retained candidates. Refuse a mismatching installed definition on an
unchanged basis. A digest change alone does not authorize schema replacement.

Use C217's separately issued read and write authorities on the same selected
Project database as C211. Correlate the staging receipt to the issued C211
writer and the `<jobId>/projection` receipt to the issued C217 writer. A
known refusal is not a publication. Unknown settlement is not retried even
if the published table can be read back.

## Formal Identity

```lean
import C217

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Foreground Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection)

def endpoint_identity : EndpointIdentity := ⟨.atomProjection, "publish_atoms_and_relations", some .background⟩
def endpoint_id : String := "EP28"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.AtomPublication.access
```

## Formal Contract

```lean
def publish_atoms_and_relations (binding : FormalSpec.Api.IpcBinding) : FormalSpec.Api.IpcContract access := Anechoic.AtomPublication.contract binding
```

## Formal Solution

```lean
def publication_evidence := Anechoic.AtomPublication.agrees_with_model

-- Native RO supplies exact retained carriers and complete installed row images;
-- the scoped adapter supplies C213's ModelEntity, input JSON and fixture resolvers.
-- Unavailable scoped rules refuse the batch; no Formal Declaration is executed.
-- External validation returns exactly one content/basis/receipt-bound verdict per path.
-- The native RW transaction compares exact contents and installed row images before
-- publishing; no live C213 driver or completed SQL lowering bridge is asserted.

namespace publish_atoms_and_relations

@[imports] def imports : FormalSpec.SolutionImports :=
  [.db_adapter .ro, .db_adapter .rw]

end publish_atoms_and_relations

example : publish_atoms_and_relations.imports.within Anechoic.AtomPublication.access = true := by decide

@[endpoint]
def publish_atoms_and_relations (database : ProjectDatabase) (issued_staging_writer : Connection .rw)
    (reader : Connection .ro) (ports : Anechoic.AtomPublication.Scoped.Ports)
    (trace : String) (input : ProjectionInput) : PipelineReply ProjectionCommit :=
  Anechoic.AtomPublication.Scoped.publish database issued_staging_writer reader ports trace input

example (binding : FormalSpec.Api.IpcBinding) :
    Anechoic.AtomPublication.Scoped.solution_type (Anechoic.AtomPublication.contract binding) :=
  publish_atoms_and_relations
```
