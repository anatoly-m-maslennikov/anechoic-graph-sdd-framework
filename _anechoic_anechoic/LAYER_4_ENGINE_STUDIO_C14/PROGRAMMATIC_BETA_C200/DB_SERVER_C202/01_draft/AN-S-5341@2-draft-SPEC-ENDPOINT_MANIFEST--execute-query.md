---
atom_family: SPEC
atom_id: AN-S-5341
container:
  component: C202
tier: 2
context:
  template: endpoint_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

execute_query

## Purpose

Execute admitted SQL and return the database outcome.

## Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def entryIdentity : EntryIdentity := ⟨.dbServer, "execute_query", .endpoint⟩
```

## Contract

```lean
/-
Execute SQL only through the live connection issued by this server for
the request's database path and access mode. Refuse unknown or
mismatched handles before native execution.
-/

def entryContract (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) :=
  Anechoic.DbServer.execute_query binding mode
```

## Solution

```lean
/-
`execute_query` takes one read-only SQL statement and its parameters
in RO mode. In RW mode it takes a nonempty, ordered batch of SQL
statements. A successful write returns a receipt after DuckDB confirms
commit. The receipt identifies the connection, transaction, and commit.
Use a separate RO query for rows. A native abort leaves the transaction
unapplied. Loss of a dispatched write reply leaves the outcome
unknown.

DuckDB validates and executes the supplied SQL. The server owns database
connections and transaction settlement. Callers own Project schema and
workflows and submit their database changes as SQL.

Invalid requests return `invalid_input`. Failures of admitted operations
return `internal_error` with a typed cause and trace. Each terminal
reply corresponds to the request that produced it.

Bind SQL execution to a matching live registry entry for the
server instance, connection ID, path and mode. Return `invalid_input`
before native execution for a stale or mismatched handle.

Keep each shared RW connection with its current batch through native
transaction settlement before starting another batch on that connection.

Classify invalid SQL as caller input only when DuckDB identifies the
input error and the operation has no committed effects. Return commit
success only for a matching receipt. Claim an abort only when native
evidence confirms it for the same connection and transaction ID.
Use a typed cause and trace. Report an unknown outcome for the
submitted transaction when its settlement evidence is missing or
does not match.
-/

namespace Anechoic.DbServer.execute_query

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.execute_query

@[solution_function]
def execute_query (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (mode : FormalSpec.AccessMode) : (sql_signature mode).1 → DatabaseReply (sql_signature mode).2 :=
  match mode with
  | .ro => fun request => reply (read_from_open_connection exchange native registry request)
  | .rw => fun request => reply (commit_ordered_transaction exchange native registry request)
```
