---
atom_family: SPEC
atom_id: AN-S-5382
container:
  component: C221
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: archived
  version: 4
  updated_at: '2026-12-25T00:23:08Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5382@3
---

## Summary

query_run

## Purpose

Run one DuckDB-parsed `SELECT`, including a `WITH` clause, against the
explicitly selected Ready Project connection. Reject SQL that does not parse
and prepare as exactly one `SELECT`; report the refusal as a SQL error.
Return one bounded inline `json_matrix`, or an explicit failure if the
complete reply does not fit. A query ID identifies this response only. Do
not save SQL, retain Results, paginate, export, or retry an unsettled call.

Do not add a separate access policy, SQL object allowlist, or external-read
restriction to this endpoint. The adapter's existing RO operation is the
SQL execution boundary. The endpoint does not change trusted RW behavior.

## Formal Identity

```lean
import C221

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.ReleaseQuery

def endpoint_identity : EndpointIdentity := ⟨.workbench, "query_run", some .end_user_request⟩
def endpoint_id : String := "EP40"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := c221Access
```

## Formal Contract

```lean
def query_run : FormalSpec.Api.ApcContract access := queryOwner
```

## Formal Solution

```lean
@[endpoint]
def query_run : queryOwnerSolutionType Contract.query_run := solveQueryOwner
```
