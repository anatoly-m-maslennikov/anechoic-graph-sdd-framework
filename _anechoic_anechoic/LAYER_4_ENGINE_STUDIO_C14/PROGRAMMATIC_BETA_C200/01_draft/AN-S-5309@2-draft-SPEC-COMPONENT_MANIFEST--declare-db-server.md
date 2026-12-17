---
atom_family: SPEC
atom_id: AN-S-5309
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T15:38:27.321842+00:00'
---
## Summary

Declare DB Server

## Purpose

Create or open databases, execute SQL, and report server readiness.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C202',
    layer=2,
    name='DB Server',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Boundaries

```python
{}
```

## Formal Boundaries

```lean
import Manifest

open Anechoic.Programmatic

def componentBoundaries := (manifest .dbServer).allow
```

## Component Contract

```lean
import LocalDatabase

namespace Anechoic.DbServer

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase

def access : Api.Access where
  db.request_effects := [.create_database, .commit_transaction]

def health (binding : LocalBinding) : IpcContract access :=
  ipc_endpoint access binding (.only [.component "Engine Runtime"]) "health" Unit StartupHealth

def create_database (binding : LocalBinding) : IpcContract access :=
  ipc_endpoint access binding (.only [.component "DB Adapter"]) "create_database" DatabasePath CreatedDatabase
    (.database_request .create_database)

def open_database (binding : LocalBinding) (mode : AccessMode) : IpcContract access :=
  ipc_endpoint access binding (.only [.component "DB Adapter"]) "open_database" DatabasePath (Connection mode)

def execute_query (binding : LocalBinding) (mode : AccessMode) : IpcContract access :=
  let (request, reply) := sql_signature mode
  ipc_endpoint access binding (.only [.component "DB Adapter"]) "execute_query" request reply
    (match mode with | .ro => .none | .rw => .database_request .commit_transaction)

end Anechoic.DbServer
```

## Solution

### Imports

```lean
import SolutionImports

open FormalSpec

namespace Anechoic.DbServer

@[imports] def imports : SolutionImports :=
  [.module "libduckdb_sys", .module "duckpgq"]

end Anechoic.DbServer
```

The DB Server uses the [DuckDB C API](../DB_SERVER_C202/01_draft/AN-S-5874@1-draft-SPEC-IMPORT_MANIFEST--duckdb.md)
with the [DuckPGQ extension](../DB_SERVER_C202/01_draft/AN-S-5894@1-draft-SPEC-IMPORT_MANIFEST--duckpgq.md).

### Operational behavior

The Rust DB Server runs as a local process and serves a Unix socket.
Engine Runtime probes readiness. The Python DB Adapter calls the database
Endpoints. The server accepts more than one database path.

`create_database` creates an empty database at the requested path and
fails if that path already exists. `open_database` opens an existing
database in the requested RO or RW mode. The server reuses one
connection for each path and mode until it stops. Callers using that
connection share its SQL session state. A new server instance starts
with no issued connections.

If the new database is confirmed and cleanup fails, report
`create_cleanup_failed` with the creation receipt. Keep the created
database at the requested path.

`execute_query` takes one read-only SQL statement and its parameters
in RO mode. In RW mode it takes a nonempty, ordered batch of SQL
statements. A successful write returns a receipt after DuckDB confirms
commit. The receipt identifies the connection, transaction, and commit.
Use a separate RO query for rows. A native abort leaves the transaction
unapplied. Loss of a dispatched create or write reply leaves the outcome
unknown.

`health` reports whether this server instance can accept database
requests. The server can report readiness before opening a database.

DuckDB validates and executes the supplied SQL. The server owns database
connections and transaction settlement. Callers own Project schema and
workflows and submit their database changes as SQL.

Invalid requests return `invalid_input`. Failures of admitted operations
return `internal_error` with a typed cause and trace. Each terminal
reply corresponds to the request that produced it.

Each Endpoint has a [Solution function](../_SPEC/FORMAL_LEAN/policy-library/DbServerSolution.lean). Use the native
create result or the open result for the requested mode before producing
a receipt. Serialize lookup, native open and registration for each path
and mode. Bind SQL execution to a matching live registry entry for the
server instance, connection ID, path and mode. Return `invalid_input`
before native execution for a stale or mismatched handle.

Load the packaged DuckPGQ extension and enable its SQL grammar on each
new Project SQL connection before registering its handle. If either step
fails, return `open_failed` and leave the connection unregistered.
A reused connection retains its initialized grammar. Project graph SQL
uses the existing `execute_query` Endpoint and its RO or RW rules.

Keep each shared RW connection with its current batch through native
transaction settlement before starting another batch on that connection.

Classify invalid SQL as caller input only when DuckDB identifies the
input error and the operation has no committed effects. Return commit
success only for a matching receipt. Claim an abort only when native
evidence confirms it for the same connection and transaction ID.
Use a typed cause and trace. Report an unknown outcome for the
submitted transaction when its settlement evidence is missing or
does not match.

### Startup

Engine Runtime launches the DB Server and calls its private `health` Endpoint.
Once it is ready, the DB Adapter can call `create_database` and `open_database`.

## Exact Spec references

- [AN-S-5339@2-draft](../DB_SERVER_C202/01_draft/AN-S-5339@2-draft-SPEC-ENTRY_MANIFEST--create-database.md) · create_database
- [AN-S-5340@2-draft](../DB_SERVER_C202/01_draft/AN-S-5340@2-draft-SPEC-ENTRY_MANIFEST--open-database.md) · open_database
- [AN-S-5341@2-draft](../DB_SERVER_C202/01_draft/AN-S-5341@2-draft-SPEC-ENTRY_MANIFEST--execute-query.md) · execute_query
- [AN-S-5418@1-draft](../DB_SERVER_C202/01_draft/AN-S-5418@1-draft-SPEC-ENTRY_MANIFEST--health.md) · health
