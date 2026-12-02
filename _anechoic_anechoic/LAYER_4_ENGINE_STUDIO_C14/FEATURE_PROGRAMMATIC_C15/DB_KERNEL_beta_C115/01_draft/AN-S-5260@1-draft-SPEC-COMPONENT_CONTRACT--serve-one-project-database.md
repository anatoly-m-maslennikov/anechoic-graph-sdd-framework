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

Non-frontend Components can use RO and RW through their corresponding DB
adapter libraries. Admit each call against the calling Component, its
declared interface, its Project instance, and its operation grant. Enforce
the caller and grant checks at the server. Verify use of the adapters in
the code and call graph. Reject requests that lack a valid binding.

Admit neither MCP nor the IWE Console frontend to either interface. Give
them no DB adapter import permission, client declarations, or DB grants.
The API Backend owns their mediated operations. Its own database calls
are subject to the same admission rules as other non-frontend callers.

RO admits read-only SQL and gives independent readers a complete committed
snapshot per request. RW serializes authorized writes and publishes each
bounded batch in one transaction. The Workbench operation route uses RW
because it can create or change Results and saved state. Its operation
grants remain separate from arbitrary SQL writes. If a batch or publication fails, roll
back its projection and Result changes and return an error receipt.

C115 has zero cross-Component code imports and exports and zero outbound
Component calls. Each adapter is a library in the caller's process. RO
imports no Programmatic Component. RW may import only RO.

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
failure keeps the server unready and permits a clean retry. Production
startup requires a non-null admitted selection.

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
publication grant. Explicit fixture mode retains the fixture routes.
Refuse carrier and containment shapes outside the admitted projection.

Derive observed Header columns and values in schema mode 2 from the
admitted Atom capture. Publish the Current Atom and carrier roles in
the same transaction. Refuse mode 1 before activation until qualified.

C45 can relay typed watcher facts and owner-local observation snapshots
under the existing publication grants. Startup and the rebuild targets
that own those roles require an explicit snapshot. Covered-empty is a
snapshot. Graph and Result rebuilds admit no observation facts.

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
