---
atom_family: SPEC
atom_id: AN-S-5378
container:
  component: C207
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 4
  updated_at: '2026-12-25T19:00:43Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5378@3
---

## Summary

mcp_call_tool

## Purpose

Forward exactly one admitted invocation through C206, preserving the selected
Project target, session, and exchange correlation unchanged. C206 forwards
the C221 reply unchanged. For `query_run`, C221 produces the complete,
internal, read-only matrix; C207 is the only boundary that selects its client
result delivery:

* when the compact UTF-8 matrix is strictly smaller than 4096 bytes, return
  the unchanged `json_matrix` dictionary from the internal read-only matrix;
* when it is 4096 bytes or larger, request one complete CSV through the
  selected, admitted Project-scoped C210 writer port beneath
  `.anechoic_tmp/query_results`, then return exactly
  `{"result_file":{"path":"<exact-relative-path>","format":"csv"}}`.

The file branch is conditional on an observed scoped C210 writer receipt for
that single complete CSV. C207 selects and serializes the reply but does not
perform the low-level file mutation or own raw operating-system calls. This
Draft does not claim proof of operating-system path containment, CSV serializer
behavior, or any broad runtime file grant. A missing, mismatched, incomplete,
or failed receipt is a terminal delivery error. Do not replay the owner call or
return a partial, alternate, retained, or synthetic result.

The landed C207 implementation currently uses raw `os` calls in
`query_result_delivery.py`; that conflicts with C210's Active one-interface
file policy and is implementation drift, not authority for this Draft.

`db query_run` is not the 4 KiB split boundary and does not return a client
file path. Do not introduce a separate export tool, retained Results, a
256 KiB cap, new public settings, RPC methods, paths from an untrusted client,
or a broader C207/C206/C201 authority. Owner selection, Ready state, and
exchange proof remain prerequisites. The runtime wire shape is coordinated
with c78d8e41. The required later generated cases are: a 4095-byte unchanged
matrix, a 4096-byte exact `result_file` reply with an observed scoped receipt,
and missing, mismatched, incomplete, or failed receipts ending terminally with
no replay. They are not added to the Active trace by this Draft. This Draft is
not a release acceptance gate and must not be promoted until those generated
inline and CSV effects are actually proven.

## Formal Identity

```lean
import C207

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1 Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def endpoint_identity : EndpointIdentity := ⟨.mcp, "mcp_call_tool", some .end_user_request⟩
def endpoint_id : String := "EP35"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := mcp_access
```

## Formal Contract

```lean
/- The public method and typed C207 contract are unchanged.  This Draft
   refines only the observed delivery of the admitted `query_run` reply. -/
def mcp_call_tool : Api.McpContract access := releaseMcpInvoke
```

## Formal Solution

```lean
import DraftMcpCallToolResultDelivery

open Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

/- The Draft helper records only the receipt-dependent delivery decision.  It
   does not establish filesystem or serializer behavior. -/
example : draftDeliveryBoundary = 4096 := rfl
```
