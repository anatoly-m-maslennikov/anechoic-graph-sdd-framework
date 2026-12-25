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
  version: 5
  updated_at: '2026-12-25T16:17:32Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5382@4
---

## Summary

query_run

## Purpose

Run one DuckDB-parsed `SELECT`, including a `WITH` clause, against the
explicitly selected Ready Project connection. Reject SQL that does not parse
and prepare as exactly one `SELECT`; report the refusal as a SQL error.
Return one bounded inline `json_matrix`, or an explicit failure if the
complete compact `json_matrix` result object exceeds 262144 UTF-8 bytes.
The byte limit applies to that complete result object, not an MCP envelope;
the reply is never truncated. A query ID identifies this response only. Do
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
/- The byte count is the runtime-provided size of the compact result object.
   This formal model does not prove Python JSON serialization. -/
def inline_result_limit_bytes : Nat := InlineResultContract.limitBytes
def inline_json_matrix_delivery := InlineResultContract.decideDelivery
def query_run : FormalSpec.Api.ApcContract access := queryOwner
```

## Formal Solution

```lean
@[endpoint]
def query_run : queryOwnerSolutionType Contract.query_run := solveQueryOwner
```
