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
  status: draft
  version: 7
  updated_at: '2026-12-26T00:00:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5382@6
---

## Summary

query_run adaptive complete result delivery

## Purpose

This Draft is the successor to Active `AN-S-5382@6`; it does not modify or
promote that Active carrier. Run exactly one DuckDB-parsed `SELECT`, including
a `WITH` clause, through the selected Ready Project's existing trusted
read-only connection. The database operation remains the existing single
DuckDB `SELECT`/CTE/RO operation; this Draft neither changes trusted RW
behavior nor adds an object allowlist, external-read restriction, or broad
filesystem grant.

The client still supplies no delivery selector. The only optional existing
shape marker is `result_format: "json_matrix"`. After result construction, the
delivery boundary measures the compact `json_matrix` UTF-8 payload alone,
excluding the MCP envelope. Under 4096 bytes it returns the complete inline
`json_matrix` object. At 4096 bytes or more it writes one complete CSV under
the already-selected Project at
`.anechoic_tmp/query_results/<id>.csv`, then returns exactly
`{"result_file":{"path":<relative>,"format":"csv"}}`. There is no 256 KiB
cap.

Delivery failure is explicit and terminal. A delivery attempt is not retried
or replayed, and this endpoint has no retained Results, paging, or export
tool. The CSV is a narrow selected-Project delivery effect; runtime owner and
sink coordination is intentionally outside this Draft.

The byte count is an input premise from the serializer boundary. The Lean
model specifies threshold selection and response shape; it does not claim to
prove the Python serializer's UTF-8 byte count.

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
open Anechoic.Programmatic FormalSpec.Api
open Anechoic.Programmatic.Endpoint.ReleaseQuery

/-- The existing DB read binding remains the SQL authority. CSV delivery is
scoped by the selected Project runtime owner, not by a new broad access grant. -/
def access : FormalSpec.Api.Access := c221Access
```

## Formal Contract

```lean
import DraftQueryRunOwnerSolution

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery

def query_run : FormalSpec.Api.ApcContract access := draftQueryOwner
```

## Formal Solution

```lean
import DraftQueryRunOwnerSolution

open Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery

@[endpoint]
def query_run : draftQueryOwnerSolutionType draftQueryOwner := solveDraftQueryOwner
```

## Promotion Trace Integration

When and only when this Draft is promoted, replace the one current query case
in `ReleaseEffectTrace` with the two slots defined by
`futureTraceCases`: the preserved `stage1-query-001` (`query.inline_read_only`) and
`stage1-query-001-csv` (`query.complete_csv`). Both have no predecessors and
preserve the current authoring slots `stage1-create-002` through
`stage1-copy-005`; coverage becomes six cases rather than five. The emitter
must record the shared fields `sql` and `result_format`, plus its chosen
branch evidence. The `query.complete_csv` case alone must carry a generated
`csv_fixture: {sql: string, columns: list[string], rows: list[list[string]]}`.
The release consumer must generate deterministic SQL whose compact UTF-8
`json_matrix` crosses 4096 bytes and must derive its exact columns and rows;
this Draft supplies no hand-authored acceptance fixture. Do not change the
existing Active trace output, its current case ID, or its five-case guard while
this Draft remains unpromoted.
