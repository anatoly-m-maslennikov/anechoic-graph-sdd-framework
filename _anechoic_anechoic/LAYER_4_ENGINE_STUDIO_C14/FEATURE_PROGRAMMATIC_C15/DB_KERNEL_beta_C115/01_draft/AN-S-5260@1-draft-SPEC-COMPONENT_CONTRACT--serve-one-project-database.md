---
atom_family: SPEC
atom_id: AN-S-5260
container:
  component: C115
tier: 0
context:
  template: component_contract
  viewpoint: SPEC
relations:
  ANSWERS:
  - AN-S-5259@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T22:40:18+00:00'
---
## Summary

Serve admitted query databases

## Guarantee

Each Project has one live DuckDB database file. C115 opens and owns that
file. All read-only and read-write sessions for the Project use the same
database instance. The query path creates no database copy or separate
database for either access mode.

Only the provisioning owner may admit the Project database path or create
the file. Create must refuse an existing path. Bind every connection and
request to the admitted Project, Runtime, caller, endpoint, and access mode.
Reject file aliases, path substitution, and credentials for another Project.

An explicitly authorized read-write caller can execute DuckDB SQL against
the Project database, including CREATE, ALTER, DROP, INSERT, UPDATE, and
DELETE. An authorized read-only caller can read committed state and cannot
change data or schema. Existing public Workbench and catalog grants remain
read-only unless the authority declarations explicitly change.

C115 is the only process that opens the live Project database for service.
The Python owner retains source capture, transformation and rebuild logic.
It submits database work to C115 under its admitted write authority. C115
executes the work and settles the transaction without an independent open
of the file by the Python owner.

Each Project has separate grants, connections, query state, and DuckDB logs.
Disable external access and extension autoload. Read-write authority applies
to the admitted Project database. DuckDB may create its own recovery WAL
beside that file.

C111 retains only its committed catalog and exact-path read access. C21 and
C46 use C116 and C45; they receive no DB client grant. User SQL remains
restricted to the existing secured read-only boundary. The Python owner must
not confer its write authority on a public caller.

Readers see committed changes through the same database instance. A reader
already in a transaction keeps its transaction view as provided by DuckDB.
The Python owner validates the admitted Manifest, Model, Structure, catalog,
and relevant epochs before submitting projection changes.

Projection transactions commit all intended changes or roll them back.
A failed write preserves prior committed state. A lost or ambiguous response
remains unknown until authoritative evidence resolves it. One failed
invocation returns one explicit error when possible. It must not be replayed
or switched to Current.

The Python owner retains the existing C45 Workbench operation envelope and
separate authority for saved SQL definitions. `run`, `check`, `schema`,
`load` and `saved_list` remain available within their declared scopes.
Reuse the existing retained Result and Page behavior where it serves callers.

Existing Workspace and View operations retain their scoped Result behavior.
Saved definitions keep their separate write authority. The owner derives the
effective save operation from the validated Boolean save flag. Reject
malformed flags, wrong credentials and unsupported operations before dispatch.
Preserve the explicit error envelope and request binding.

A Run evaluates admitted SQL once. Reuse existing retained output and Page
contracts where supported. Preserve scope, row order, metadata and explicit
errors. Do not re-execute SQL to supply a Page or replay a failed Run.

Use only the built-in DuckDB QueryLog for C115 history. Authorized callers
read its system view with SQL. Do not create a CSV sink, a history mirror, or
an application history writer. DuckDB controls event frequency, buffering and
lifetime. Saved SQL definitions have their own lifecycle.

Keep Current as the default. Current streaming and Arrow conversion are
separate follow-up work and are not gates for the immediate C115 query check.
Reuse the existing output path where applicable. The Python owner preserves
the existing target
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

The Python owner retains source, Atom, audit, and rebuild transformation
logic. Keep those responsibilities outside C115 while moving their database
execution to the single owner.

## Acceptance evidence

Start the normal Project route with one admitted database file. Execute
CREATE, INSERT, ALTER, UPDATE, and DROP with an admitted write grant. Read
the committed changes using the read-only grant. Verify an explicit refusal
and unchanged state on an attempted read-only write. Verify rollback after
an injected write failure and verify committed state after restart.

Check the file identity throughout startup, reads, writes, rebuild, and
shutdown. Verify that none of those operations creates or activates a
database copy. Run ordinary SQL and read its event through DuckDB's system
view on the same Project. Verify that the route creates no CSV or separate
history store.

Verify the exact caller import and export declarations and the complete
native route and operation inventory. Verify rejection for an excluded
caller, wrong Runtime or Project, wrong interface or operation, missing
credential and attempted C111 write access. Verify the separate credentials
and the C21/C46 mediated path. Preserve fixture-only audit and legacy
coverage. A Draft declaration alone does not establish code conformance,
formal compilation or runtime acceptance.
