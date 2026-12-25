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
  version: 3
  updated_at: '2026-12-24T18:48:06Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5382@2
---

## Summary

query_run

## Purpose

Execute read-only SQL through the issued C221 C209/C202 binding for the
explicitly selected Ready Project. Return one bounded `json_matrix` inline
or an explicit failure if the complete reply does not fit. A query ID only
identifies this response and cannot retrieve a retained Result. Do not save
SQL, retain Results, create Result tables, paginate, or export files.
Preserve the authenticated Project, Runtime, instance, data basis, and
exchange. Neither write nor delegate a query storage effect. Do not retry an
unsettled dispatch or fall back to Current.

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
