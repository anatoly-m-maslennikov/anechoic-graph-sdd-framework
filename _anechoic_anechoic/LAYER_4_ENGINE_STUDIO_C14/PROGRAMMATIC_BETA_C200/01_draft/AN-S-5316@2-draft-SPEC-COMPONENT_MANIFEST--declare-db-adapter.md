---
atom_family: SPEC
atom_id: AN-S-5316
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

Declare DB Adapter

## Purpose

Give Components one Python interface for local database access in
explicit RO and RW modes.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C209',
    layer=2,
    name='DB Adapter',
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

def componentBoundaries := (manifest .dbAdapter).allow
```

## Component Contract

Engine Runtime calls `provision_database`. Components can open any
server database by path in RO or RW mode. `read_sql` takes an RO
connection. `write_sql` takes an RW connection and an ordered
transaction with a caller-supplied ID. Repeated opens of the same path
and mode use the same connection for the life of the DB Server.

The Adapter forwards each admitted request once to the matching DB Server
Endpoint. It preserves the server's returned rows, confirmed receipt
or typed error. Use a table-specific failure only when the operation
or database reply identifies that table. A missing reply after a
dispatched transaction keeps the transaction ID and an unknown
outcome. Each invocation ends after its single attempt. DuckDB owns
transaction rollback.

```lean
import DbServerContract

namespace Anechoic.DbAdapter

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase

def access : Api.Access where
  calls := [⟨"C202", "create_database"⟩, ⟨"C202", "open_database"⟩, ⟨"C202", "execute_query"⟩]

def provision_database (binding : LocalBinding) : ImportContract access :=
  import_endpoint access (.only [.component "Engine Runtime"]) "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write"
    "provision_database" DatabasePath CreatedDatabase (DbServer.create_database binding)

def open_read (binding : LocalBinding) : ImportContract access :=
  import_endpoint access .any_component "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read"
    "open_read" DatabasePath (Connection .ro) (DbServer.open_database binding .ro) (some .ro)

def open_write (binding : LocalBinding) : ImportContract access :=
  import_endpoint access .any_component "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write"
    "open_write" DatabasePath (Connection .rw) (DbServer.open_database binding .rw) (some .rw)

def read_sql (binding : LocalBinding) : ImportContract access :=
  import_endpoint access .any_component "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read"
    "read_sql" ReadRequest QueryRows (DbServer.execute_query binding .ro) (some .ro)

def write_sql (binding : LocalBinding) : ImportContract access :=
  import_endpoint access .any_component "FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write"
    "write_sql" TransactionRequest CommitReceipt (DbServer.execute_query binding .rw) (some .rw)

end Anechoic.DbAdapter
```

## Solution

The Endpoint Solutions below dispatch once to C202. Use the server
instance and invocation ID to correlate the response. Check both
success and error payloads against the admitted operation, including
path and transaction IDs where the payload reports them. A confirmed
creation in an error reply must name the requested path and server.
Forward validated typed errors with their traces and warnings.

For create and write, keep the outcome unknown when dispatch was
possible and the transport supplies no valid terminal reply. Return a
server-unavailable error when the transport proves it did not dispatch.

## Exact Spec references

- [AN-S-5342@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5342@2-draft-SPEC-ENTRY_MANIFEST--open-read.md) · open_read
- [AN-S-5343@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5343@2-draft-SPEC-ENTRY_MANIFEST--open-write.md) · open_write
- [AN-S-5344@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5344@2-draft-SPEC-ENTRY_MANIFEST--read-sql.md) · read_sql
- [AN-S-5345@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5345@2-draft-SPEC-ENTRY_MANIFEST--write-sql.md) · write_sql
- [AN-S-5346@2-draft](../DB_ADAPTER_C209/01_draft/AN-S-5346@2-draft-SPEC-ENTRY_MANIFEST--provision-database.md) · provision_database
