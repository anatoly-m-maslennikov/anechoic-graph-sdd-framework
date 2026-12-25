---
atom_family: SPEC
atom_id: AN-S-5316
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 5
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5316@4
---

## Summary

Declare DB Adapter

## Purpose

Give Components one Python interface to the DB Server with explicit RO and RW modes.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C209"
  parent := "C200"
  name := "DB Adapter"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
  order_number := some 8
  execution := some "In-Process"
```

## Formal Access

```lean
import DbServerContract

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase

namespace Anechoic.DbAdapter
def access : Api.Access where
  calls := [⟨"C202", "create_database"⟩, ⟨"C202", "open_database"⟩, ⟨"C202", "execute_query"⟩]
end Anechoic.DbAdapter
```

## Formal Contract

```lean
namespace Anechoic.DbAdapter

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase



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
    "write_sql" TransactionRequest TransactionResult (DbServer.execute_query binding .rw) (some .rw)

end Anechoic.DbAdapter
```
