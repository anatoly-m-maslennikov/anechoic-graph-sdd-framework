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

Serve admitted query databases

## Guarantee

C115 is a passive Project query executor. It opens an admitted, completed
immutable database generation read-only and executes authorized queries.
It does not write the Project projection, execute publication transactions,
or select or activate a generation.

An owner-only startup or provisioning interface admits database paths. It may
create an empty DuckDB file at a supplied path, using exclusive creation that
refuses an existing path. This exception does not grant Project write authority.
Existing and newly created databases are opened read-only for query service.

One C115 process can serve two or more databases at once. Each request selects
one admitted database. Credentials, technical logs and query state are isolated
by database. A credential for one database must not authorize access to
another. Keep external file access restrictions. The investigated metadata
filesystem path values are not a release blocker.

The database path and the private listener path are independent. Validate
each owner-controlled path and reject duplicate database file identities.
Preflight admitted existing databases, grants and listener paths before
serving. If startup fails after an exclusive creation, retain that created
database for the owner; do not remove it as a startup rollback.

The admitted Python owner executes schema changes, source capture, `stg` to
`int`, `biz` and `mrt` projections, writes, rebuild orchestration and the
publish or activate decision. It completes and closes the writable generation
before C115 opens it. C115 must not have a generic write or transaction
capability, a shared writer, or a projection publication endpoint.

Bind each generation and query to the exact Project, Runtime, endpoint,
caller and authority. Query-local state is allowed only to serve queries.
It must not write a Project projection or decide publication. C115 may write
its own technical logs, including query history and saved SQL definitions,
to an owner-admitted DuckDB log store. These writes do not grant public SQL
or callers a general write capability. An import, method choice or credential
possession does not by itself grant access.

C111 retains only its committed catalog and exact-path read access. C21 and
C46 use C116 and C45; they receive no DB client grant. User SQL remains
restricted to the existing secured read-only boundary. The Python owner must
not confer its write authority on a public caller.

Readers see only a complete published generation. The Python owner validates
the admitted Manifest, Model, Structure, catalog and relevant epochs. It
commits projection changes before activation. Workspace state must not
reference stored query output or require output remapping.

A reader already using an old generation must finish against that generation.
Keep its generation alive while an in-flight reader depends on it. Activate
a completed successor atomically; a failed handoff leaves the prior
generation available.

A failed publication preserves the previous committed projection and
Workspace state. A lost or ambiguous response remains unknown until existing
authoritative evidence resolves it. One failed invocation returns one
explicit error when possible. It must not be replayed or switched to Current.

The Python owner retains the existing C45 Workbench operation envelope and
separate authority for saved SQL definitions. `run`, `check`, `schema`,
`load` and `saved_list` remain available within their declared scopes.
There is no later Page by Result ID and no retained query output.

The admitted inner operations remain `query_log_list`, `query_log_get`,
`workspace_open`, `workspace_list`, `workspace_get`, `view_create`,
`view_duplicate`, `view_list`, `view_get`, `view_update`, `view_run`,
`view_check`, `view_focus`, `view_rename` and `view_remove`. A view must not
retain or fetch prior query output.

The separate save authority covers `run_save`, `view_run_save`, direct
`save_view` and inner Workspace `view_save`. The wrapper and operation names
alone do not grant authority.

Save operations remain separately authorized. The owner derives the effective
save operation from the validated Boolean save flag. Reject malformed flags,
wrong credentials and unsupported operations before dispatch. Preserve the
existing explicit error envelope and request binding.

Disable external access and extension autoload in the query executor. User
SQL remains a single admitted read-only statement. Query-local state may not
change the Project generation or become an independent write authority.

A Run evaluates the admitted SQL once and streams its output in bounded units
within that response. Preserve row order, column metadata and explicit failure.
Do not persist query output, create dependent Result relations, or re-execute
SQL to supply later pages. A stream failure must not be reported as success.

Technical query history is a separate database-owned logging decision. Do not
add a per-Run C115 log write or make a query wait for history persistence.
The logging mechanism and its isolation remain open. Saved SQL definitions
have a separate authorization and durable lifecycle. History expiry must not
delete a saved definition. Neither history nor definitions contain output rows.

Keep Current as the default. Current streaming and Arrow conversion are
separate follow-up work and are not gates for the immediate C115 query check.
Do not create new retained-output paths while they are deferred. The Python
owner preserves the existing target
aliases, mode-2 Header and native `content.summary` behavior, Model relation
checks, audit scopes, observation ordering and watcher coverage. It retains
explicit failure, independently initiated work, and owned cleanup semantics.

C112 remains an in-process library. It has no Runtime or independent caller
grant. Its read and write handles retain separate Runtime bindings and
credentials. Existing C69, C91, C59 and C67 compatibility remains required.

The Python owner publishes the Model and Structure catalog, lifecycle lookup
and initial Atom generation before readiness. Each later Atom or Graph change
checks its admitted scope and committed basis. It preserves covered-empty
observation snapshots, watcher ordering and relevant source receipts.

The owner derives undeclared Relation findings from the admitted Model and
Atom rows. It preserves native audit reset targets and untouched scopes.
Declared-Content and async-audit fixtures remain separately scoped evidence;
they do not grant those operations to a normal native caller.

The former C115 typed startup, Atom, audit and rebuild transformation paths,
including their upload allowance, are not the target architecture. Remove
them when the Python owner and query-execution boundary replace their complete
behavior. A Draft change alone does not authorize or prove that migration.

## Acceptance evidence

Verify the exact caller import and export declarations and the complete
native route and operation inventory. Verify rejection for an excluded
caller, wrong Runtime or Project, wrong interface or operation, missing
credential and attempted C111 write access. Verify the separate credentials
and the C21/C46 mediated path. Preserve fixture-only audit and legacy
coverage. A Draft declaration alone does not establish code conformance,
formal compilation or runtime acceptance.
