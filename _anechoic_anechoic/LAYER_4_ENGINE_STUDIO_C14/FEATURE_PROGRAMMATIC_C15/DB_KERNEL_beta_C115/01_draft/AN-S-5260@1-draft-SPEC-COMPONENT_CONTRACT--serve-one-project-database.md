---
atom_family: SPEC
atom_id: AN-S-5260
container:
  component: C115
tier: 0
context:
  template: component_contract
  lens: SPEC
relations:
  ANSWERS:
  - AN-S-5259@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve one Project database

## Guarantee

C115 is a passive Project database server. It imports and exports no
Component code and makes no outbound Component calls. Its one DB Server
API exposes the `database_read` and `database_write` interfaces on the
admitted Project socket. C45 and C111 use the single in-process C112
Database Adapter Library, with distinct read and write handles and
separately scoped credentials. A method choice conveys no authority.

On every request C115 checks the exact calling Component, admitted Runtime
and Project binding, declared interface and named operation grant before
dispatch. A declaration permits a call edge; the operation grant
independently authorizes the request. Reject missing or mismatched bindings.
C111 may obtain only a catalog and exact-path read handle. It cannot obtain
or call a write handle. C45 reads Atom and rebuild basis and uses only its
named startup, Atom, rebuild, Workbench and save operations.

C21 and C46 use the C116 HTTP API mediated by C45. They have no DB adapter
import, DB client declaration or DB grant. C45's database calls remain
subject to the same server admission rules.

The private socket reads a complete admitted request or observes EOF,
disconnect or shutdown. It writes the existing receipt or observes
the transport failure. No elapsed limit decides either outcome.
A failed invocation ends with one explicit error receipt when delivery
is possible. Preserve the failure diagnostics in that receipt. Do not
retry the failed invocation or switch its route.

A rebuild that mirrors the query log waits for its owner Fence. The
acknowledgement confirms prior log work. A failed acknowledgement or
loss of its sender makes the operation unavailable before publication.
Acknowledgement alone establishes neither commit nor rollback. The
existing publication transaction owns those outcomes.

These rules do not change the private launch input, grants, staging
expiry, or Result retention. For explicitly selected native mode 2 only,
the server may admit one finite, server-owned expanded upload profile for
the committed Graph-enabled all basis, including its existing alias.
The request cannot select or increase its limits. Keep the ordinary
ceilings for other targets, Graph-disabled all, startup and Atom uploads.
Refuse over-limit input with one explicit error and release owned staging.

Select a profile only after its complete upload, decode, transaction,
Result refresh and cleanup workspace has measured headroom under an
explicitly supported deployment concurrency envelope. The qualification
run and its guard are evidence; neither reserves production space. Until
that envelope is approved, expanded ordinary admission remains held.

The RO interface gives independent readers a complete committed snapshot
per request, subject to the named operation grant. Native clients have no
generic SQL grant. RW serializes authorized writes and publishes each
bounded batch in one transaction. The Workbench operation route uses RW
because it can create or change Results and saved state. Its operation
grants remain separate from arbitrary SQL writes. If a batch or publication fails, roll
back its projection and Result changes and return an error receipt.

C112 has no Runtime, server or independent caller identity. Its explicit
`open_read()` and `open_write()` factories require an exact Runtime binding
and separately scoped credential. They return distinct handles; no mode
argument or credential substitution is permitted. C112 sends the calling
Component's identity. Its static leaf exports and imports restrict callers;
they do not replace C115 grant enforcement.

Runtime admission must explicitly select C115 for production publication.
The server checks the private endpoint, Project instance, Project and
control roots, exact Manifest revision and digest, Model descriptor pin,
and tied Structure snapshot identity and digest.

C45 owns startup and ongoing Atom publication. Each uses its own typed
RW grant and supports stage, seal, commit, and discard. Bind each upload
to the endpoint, caller, Project, operation, and upload UUID. C45 uses
the typed RO Atom basis for publication.

Startup commits the Model and Structure catalog, lifecycle lookup, and
first Atom generation together before the server becomes ready. A
failure keeps the server unready. A later caller-initiated startup is a
separate invocation and must pass normal admission. Production startup
requires a non-null admitted selection.

Ongoing Atom publication checks the committed catalog generation, Atom
epoch, and resolved Project-relative source scope. It commits in one
transaction. A failure preserves the last committed generation and
retained Results. Return the reason and affected scope for a rejected
capture.

C111 uses its own catalog-only RO credential. It can read the committed
catalog and resolve a unique Current or exact Atom revision in that
catalog generation. Its source receipt remains independent of
projection publication. C111 has no RW grant.

After committed startup, C45 can use the private Workbench operation
route. Bind each credential to the admitted C115 Runtime, exact socket,
Project instance, Manifest, Model, and Structure. Validate the caller,
instance, and effective operation before dispatch.

The Workbench credential authorizes these exact operations.

- Direct operations are `run` without save, `page`, `check`, `schema`,
  `load`, and `saved_list`.
- Inner operations are `query_log_list`, `query_log_get`,
  `workspace_open`, `workspace_list`, `workspace_get`, `view_create`,
  `view_duplicate`, `view_list`, `view_get`, `view_update`, `view_run`
  without save, `view_check`, `view_fetch`, `view_focus`, `view_rename`,
  and `view_remove`.

A separate credential authorizes `run_save`, `view_run_save`, direct
`save_view`, and inner Workspace `view_save`. The server derives
`run_save` and `view_run_save` from their respective Boolean save flags.
The wrapper and operation prefixes confer no authority.

A Run evaluates the admitted SQL once. Stream large output in bounded
units into one stable retained Result. Preserve Result identity, order,
metadata, lifetime, Page behavior and explicit failure semantics. Avoid a
redundant whole-result copy when these semantics and authority are preserved.

Refresh sees the staged publication and earlier dependent Results. Commit
the publication and affected Results atomically. Apply the same no-redundant-
copy requirement where the secured SQL boundary and transaction semantics
can be preserved. A missing safe implementation keeps this requirement open.

Keep Result pin, unpin, and drop internal to the selected server.
Keep Current as the default. Keep each selected Project's requests and
Result IDs on one kernel.

Only C45 may read `rebuild_basis` or issue `rebuild_publication`.
Use a different singleton credential for each route. Bind the basis to
the admitted Runtime, endpoint, Project, Manifest, Model, Structure,
catalog generation, Atom and Graph epochs, and resolved Current target.

Seal the upload UUID against that basis and validate it again at commit.
Result-only scopes admit zero source frames. Graph-only rebuild follows
AN-S-5194@7. Refuse an explicit Graph target when Graph is disabled.
Allow `all` in a Graph-disabled Project without Graph input.

Commit projection and affected Result changes together. Install
replacement IDs and Workspace references after commit. A failure
preserves the previous projection and Result IDs.

The selected server has no generic SQL grant or independent Graph
publication grant. Native `/database/read` and `/database/write` are denied.
Explicit standalone fixture mode retains the legacy and generic SQL wire.
Refuse carrier and containment shapes outside the admitted projection.

Derive observed Header columns and values in schema mode 2 from the
admitted Atom capture. Publish the Current Atom and carrier roles in
the same transaction. Refuse mode 1 before activation until qualified.

The selected C45 Project Backend owns the watcher history through C15's
non-Runtime library. C45 relays typed facts using its existing publication
grants. The Current C59 Runtime retains ownership of its own history and
SQL mirror. C115 has no watcher file access.

Startup and rebuild targets that own observation roles require an explicit
snapshot. Covered-empty is a snapshot. Graph and Result rebuilds admit no
observation facts.

Selected native mode 2 requires admitted Model relations and the scoped
observation and Result refresh contract independently of the credentials
in the grant file. The native Atom projection exposes the synthetic
`content.summary` shape of Current `34ff806b`. This evidence does not
establish the general declared Content contract of AN-S-2565.

Derive undeclared relation findings from the committed Model and the
admitted Atom rows. Keep intake evidence in its own role. Rebuild
`atom_schema_issues` with the Atom projection. Reset the other native
audit roles in the admitted rebuild scope.

The separately built declared Content fixture admits the named C45
`atom_audit_basis` and `atom_audit_publication` credentials. It binds
audit jobs to the admitted Project, catalog, Atom generation, coverage
and ordering fence. The basis pages committed Content. Async publication
can replace only its four scoped audit roles and derived revision issues.
Normal native selection rejects both async audit credentials and
caller-supplied Content and audit facts.

## Acceptance evidence

Verify the exact caller import and export declarations and the complete
native route and operation inventory. Verify rejection for an excluded
caller, wrong Runtime or Project, wrong interface or operation, missing
credential and attempted C111 write access. Verify the separate credentials
and the C21/C46 mediated path. Preserve fixture-only audit and legacy
coverage. A Draft declaration alone does not establish code conformance,
formal compilation or runtime acceptance.
