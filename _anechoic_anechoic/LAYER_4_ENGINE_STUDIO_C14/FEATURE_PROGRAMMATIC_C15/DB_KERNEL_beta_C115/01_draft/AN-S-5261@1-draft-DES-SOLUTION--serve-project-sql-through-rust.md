---
atom_family: SPEC
atom_id: AN-S-5261
container:
  component: C115
tier: 0
context:
  template: solution
  lens: DES
relations:
  ANSWERS:
  - AN-S-5260@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve Project SQL through Rust

## Claim

### Prose Claim

Run C115 as a passive Project database server. Keep DuckDB behind a private
Unix socket. Its one DB Server API has separate `database_read` and
`database_write` formal interfaces. C112 provides one in-process library
with `read.open_read()` and `write.open_write()`. The factories require an
exact Runtime binding and separately scoped credentials and return distinct
handles. There is no mode switch. A method choice conveys no authority.
Check caller, Runtime, Project, interface and named operation on every
request. Use the RW surface for publication and Workbench operations.

Bind the transport grant to an authenticated calling Component, the
Project instance, and the allowed operations. Issue the grant through the
approved Runtime boundary. Enforce the binding on the server. Deny
requests with no binding, a mismatched binding, or an excluded caller.
Do not grant either interface to MCP or the IWE Console frontend. Their
Workbench operations go through the API Backend.

Use secured reader connections for single read-only SQL statements.
For Run, evaluate once and use bounded streaming for large output. Keep
one stable retained Result for Page, with its order, metadata, lifetime and
explicit failure behavior. Avoid redundant whole-result copies where the
existing semantics and authority remain intact.

Refresh must see the staged publication and earlier dependent Results and
commit their changes atomically. Avoid redundant copies only where secured
SQL evaluation and this transaction visibility remain intact. The safe
refresh implementation remains to be established.

Disable extension autoload and external access and lock the configuration
before serving. Serialize RW batches. Commit publication, projection,
and affected Result changes together. On failure preserve the last
complete generation and return the error receipt.

The C112 library runs inside admitted callers and owns no Runtime or grant.
Its closed package exposes only declared leaf symbols. C111 can obtain only
its catalog and exact-path read handle; C45 has the declared read and write
entry points. The server imports no Component, exports no Component code,
and makes no outbound Component calls. Static imports do not grant access.

Start the explicitly selected C115 server with a private Runtime grant
file bound to its socket and Project. The file pins the admitted
selection, Model descriptor, Structure snapshot, and Status domains.
The handles receive credentials for their own exact operations.

C45 uses separate credentials for startup and Atom publication. Stage
ordered parts under an upload UUID, then seal the exact submission.
Keep staged bytes in the private Project Runtime directory. Decode
newline-terminated frames across part boundaries without concatenating
the stream in memory. For a new rebuild, validate the exact part count,
byte count, and SHA-256 at seal. Discard and failed commits release the
staging file. Restart releases every pending upload.

Commit consumes the sealed upload in one transaction. C45 reads the
committed Atom basis under a separate RO credential and supplies
canonical Project-relative events.

For startup, verify the raw Model and module data and the Structure
snapshot against the Runtime pins. Publish the lifecycle catalog and
initial Atom projection in the same transaction. Report readiness only
after commit. For ongoing publication, resolve capture scope from the
committed basis and check it again when applying the upload.

C111 reads the lifecycle catalog and resolves Atom paths through its
own RO credential. The selected server grants only the exact catalog,
typed publication, and Workbench operations in its contract. Explicit
standalone fixtures retain the legacy wire.

Preserve the existing C45 operation envelope for private
`POST /database`. The envelope contains `instance_id`, `operation`,
`args`, and `kwargs`. The Runtime grant file lists the exact operations
under distinct C45 Workbench and save bearer tokens.

For `interface_call`, require an empty `kwargs` object and two arguments.
The first is the exact inner operation name. The second is its argument
object. For Run, classify `kwargs.save`. For View Run, classify the
inner argument object's `save`. A missing flag means false. Reject a
non-Boolean flag and deny a credential for the wrong effective operation.

Deny a malformed envelope, unknown operation, or mismatched grant with
HTTP 403. An admitted Workbench request before committed startup gets
HTTP 503. After startup, an admitted operation uses the existing
Workbench result or error envelope and validates its own arguments.

Keep Current as the default. Use disposable Projects and frozen
Current artifacts to qualify the scoped Beta path. A rejected capture
reports its scope and leaves the last complete generation in place.

For selected rebuild, use `POST /database/rebuild-basis` and the stage,
seal, commit, and discard actions under `/database/rebuild-publication`.
Resolve the target on the server. For the admitted Graph-enabled all
basis, advertise only the server-owned finite expanded profile, if that
profile has completed its capacity and concurrency qualification. Bind
its digest to the first part, require contiguous bounded parts, and seal
the exact byte count, part count and digest. Revalidate the same basis at
seal and in the writer transaction. Keep the existing serialization of
expanded and ordinary staged bytes. A reservation accounts for the
Project Runtime; it is not a cross-Project filesystem reservation.

Decode only the admitted bounded Graph chunks and verify their terminator,
decoded count and digest. Preserve the fact prefix, Graph and complete
Atom ordering. On refusal, discard or failed commit, release owned staging
and return an explicit error when delivery is possible. An unknown effect
stays unknown; it cannot authorize replay or a route change.

Use Current's target aliases. The Atom and Graph flags in the basis
determine which producer frames are permitted. A Result-only rebuild
seals an empty stream. For a combined rebuild, the Graph frame precedes
the complete Atom capture. Refresh dependent Results in the same
transaction and install the identity remap after commit.

For mode 2, infer the Header shape from the admitted raw Headers.
Materialize domain rows in `mrt.atoms` and lookup fields in
`int.atom_projection_carriers`. Preserve the Current compatibility
views. Refresh affected retained Results during source publication.

Seal the typed publication fact prefix with the same ordered bytes
and checksum as the source frames. The role declarations identify
covered-empty inputs. Retain watcher timestamps and retention order.
Rebuild query-log rows from the server's own Workbench attempts.

Page the committed projected Content required by one C45 audit job.
An audit commits its covered roles and derived revision issues together.
A pending newer Atom generation keeps its audit marked pending when a
coherent earlier full seed commits.

## Implementation convergence

This Draft is the target, not a claim that the pinned code implements it.
The existing code has two adapter paths. Move the write implementation and
the pure 64 KiB `CAPTURE_PART_BYTES` and `capture_parts` primitive under
C112. Its write handle and C15 compatibility helper use that one primitive.
Keep Current SQL staging in C15 and low-level transport internal to C112.
Remove the present write-adapter import of the C15 helper. Preserve narrow
C69 `read_spec_page` and `stage_spec_batch` compatibility exports and C91's
read-error export; give C69 no C115 credential or generic adapter factory.
Reconcile C15 compatibility imports and exports and the callers' bindings
before formal compile and implementation acceptance. Preserve C59/C67
compatibility. No implementation, formal compile or runtime proof follows
from this Draft.
