---
atom_family: SPEC
atom_id: AN-S-5382
container:
  component: C221
tier: 2
context:
  template: declared_package_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-24T18:00:00Z'
---

## Summary

query_run

## Purpose

Execute read-only SQL through the issued C221 C209/C202 binding for the
explicitly selected Ready Project. Return one bounded `json_matrix` inline,
or an explicit failure if the complete reply does not fit. A query ID only
identifies this response; it cannot be used to fetch a retained Result.
Do not save SQL, store Results, create temporary Result tables, paginate, or
export files. The query grants no storage-write or delegated query-storage
rights. The response is correlated with the authenticated Project, Runtime,
instance, data basis, and exchange. Never retry unknown settlement.
The separate saved-query, paging and Workbench Drafts remain outside MVP.

## Formal Identity

```lean
import C221

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.ReleaseQuery

def endpoint_identity : EndpointIdentity := ⟨.workbench, "query_run", some .end_user_request⟩
```

## Formal Contract

```lean
def entryContract : Contract := admittedQuery

def releaseOwnerAccess : FormalSpec.Api.Access := c221Access

def releaseOwnerContract : FormalSpec.Api.ApcContract releaseOwnerAccess := queryOwner
```

## Formal Solution

```lean
def releaseOwnerSolution : queryOwnerSolutionType releaseOwnerContract := solveQueryOwner
```
