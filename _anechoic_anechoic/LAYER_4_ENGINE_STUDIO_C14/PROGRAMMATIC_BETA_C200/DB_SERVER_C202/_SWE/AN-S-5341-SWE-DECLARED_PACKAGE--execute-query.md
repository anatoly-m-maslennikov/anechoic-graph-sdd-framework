---
atom_family: SPEC
atom_id: AN-S-5341
container:
  component: C202
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

execute_query

## Purpose

Execute the submitted SQL only on a live connection whose admitted file
identity still matches, and report its outcome.

### Acceptance

- On the private local socket, verify the caller's grant, issued handle, mode,
  and the primary database identity before connection reuse or query dispatch.
- RO executes one bound statement in a native read-only transaction and settles
  that transaction before replying.
- Ordinary RW executes exactly one bound statement in one native transaction.
  An authenticated RW caller is a trusted local DuckDB administrator. It may
  use DuckDB's native local capabilities, including attaching and querying
  another local database. Do not require per-object grants, a SQL footprint,
  or a separate SQL policy parser on this path. This is not isolation from
  resources accessible to the server process. C202 retains control of
  transaction boundaries; the caller does not submit transaction control.
- The internal atomic path may execute a nonempty ordered batch for authorized
  Stage 1 operations such as schema installation and publication. Require the
  original caller's operation-specific authority through C209; RW mode, the
  immediate C209 caller, or a request flag alone does not grant batch access.
  Reject empty requests and ordinary multi-statement requests before native
  dispatch. Each entry must parse as one statement; concatenating statements
  into one SQL string does not meet the ordinary limit.
- Return a matching commit receipt and one result slot per statement, in input
  order, only after commit. The ordinary reply has one slot. A row-producing
  statement retains its columns even if it returns zero rows; a statement
  without a row result has a null slot. On abort, busy refusal, or uncertainty,
  return no statement results and preserve the declared outcome. A write error
  reporting settlement must identify the exact invocation, connection, and
  transaction.

## Formal Identity

```lean
import C202

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.LocalDatabase Anechoic.DbServer.Solution

def endpoint_identity : EndpointIdentity := ⟨.dbServer, "execute_query", some .service⟩
def endpoint_id : String := "EP3"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.DbServer.access
```

## Formal Contract

```lean
def execute_query (binding : Anechoic.LocalDatabase.LocalBinding) (mode : FormalSpec.AccessMode) : FormalSpec.Api.IpcContract access :=
  Anechoic.DbServer.execute_query binding mode
```

## Formal Solution

```lean
namespace Anechoic.DbServer.execute_query

@[imports] def imports : FormalSpec.SolutionImports :=
  [.module "libduckdb_sys"]

end Anechoic.DbServer.execute_query

@[endpoint]
def execute_query (exchange : Exchange) (native : NativeOperations) (registry : ConnectionRegistry)
    (active : List NativeWrite) (mode : FormalSpec.AccessMode) :
    (sql_signature mode).1 → List NativeWrite × DatabaseReply (sql_signature mode).2 :=
  match mode with
  | .ro => fun request => (active, reply (read_from_open_connection exchange native registry request))
  | .rw => execute_owned_write exchange native registry active
```
