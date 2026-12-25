---
atom_family: SPEC
atom_id: AN-S-5371
container:
  component: C206
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 4
  updated_at: '2026-12-26T00:00:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5371@3
---

## Summary

invoke_tool — owner routing and Backend result split

## Purpose

This Draft succeeds Active `AN-S-5371@3` without modifying or promoting it.
Require the explicit selected Project and its existing C201 Ready binding before
selecting an owner. Preserve the C218 lifecycle routes and their owner-settled
effects. For `query_run`, C206 calls C221's declared owner interface and
receives the complete internal `json_matrix`; C221's database work remains
behind its C209 adapter path.

C206 has two distinct Backend method entries, without a delivery selector or a
stable external HTTP pathname. Both first run the same admitted owner execution.
The MCP entry measures the compact UTF-8 matrix payload, not an MCP envelope.
Below 4096 bytes it returns that matrix unchanged. At 4096 bytes or more, C206
converts the complete result to CSV and invokes one selected-Project-scoped C210
writer port with confined CSV bytes. Only a complete, matching C210 receipt for
`.anechoic_tmp/query_results/<filename>.csv` permits exactly
`{"result_file":{"path":".anechoic_tmp/query_results/<filename>.csv","format":"csv"}}`.
The IWE entry returns the complete matrix regardless of size and has no C210
writer parameter or file effect. A failed MCP receipt is terminal; no replay,
export field, fallback, direct filesystem call, or database passthrough is
admitted. C207 is only a thin relay of the C206 MCP response. The IWE entry
does not release or qualify Console in Stage 1.

This Draft binds both private Backend method entries to the existing typed
C206 selected-owner route and to a private C201 scope receipt. The receipt must
match the selected binding and the existing C201 readiness predicate before
C221 can run. `mcpInvoke` accepts only a successful C221 provider envelope
whose selected Project, scope, provider, endpoint, and exchange already pass
`checkQueryEnvelope`; it can then use exactly one proposed selected-Project
C210 temporary-CSV port. `iweInvoke` uses the same C201/C221 execution but has
no C210 port or write branch. Both terminalize unavailable, uncorrelated, or
non-success responses; no fallback, reset, replay, direct filesystem call, or
database bypass is modeled.

The current Active C210 `apply_file_effects` contract still has a different
`ApplyRequest`/`FileHandle` shape and a caller rule that excludes C206. The
Draft's narrow `C210TemporaryCsvPort` is therefore a promotion prerequisite,
not an asserted C206 grant or implementation proof. Operator policy must
introduce and admit that exact port before staged generation can realize the
MCP artifact effect.

## Formal Identity

```lean
import C206

open FormalSpec Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic.Endpoint.Stage1 Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def endpoint_identity : EndpointIdentity := ⟨.apiBackend, "invoke_tool", some .end_user_request⟩
def endpoint_id : String := "EP32"
```

## Formal Access

```lean
open FormalSpec Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def access : Api.Access := releaseBackendAccess
```

## Formal Contract

```lean
open FormalSpec Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def invoke_tool : Api.HttpContract access := releaseInvoke
```

## Formal Solution

```lean
import DraftC206SplitDeliveryIntegration

open Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.DraftSplitDelivery

/-- Draft integration import pin:
`DraftC206SplitDeliveryIntegration.lean`
SHA-256 `a818a1de6fce585315c6e31a660b02ea0ceeb3f66a815e0f70283c8f819fc203`. -/
def mcp_invoke := mcpMethod
def iwe_invoke := iweMethod
```

## Formal Checks

```lean
import DraftC206SplitDeliveryIntegration

open Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.DraftSplitDelivery

#guard (4096 : Nat) == inlineBoundary
#guard BackendMethod.mcpInvoke != BackendMethod.iweInvoke
#check @mcpMethod -- C201 receipt, typed owner ports, and the narrow C210 port
#check @iweMethod -- deliberately has no C210 writer parameter
```

The checked Draft integration makes C201-selected readiness, `selectQuery`,
and `checkQueryEnvelope` prerequisites of both entries. The MCP method alone
uses the C210 temporary-CSV request/receipt and only returns the exact CSV
answer after a matching scope, Project, exchange, path, format, and complete
receipt. The IWE method returns that same successful owner reply unchanged and
cannot select a writer or file result. It does not prove compact UTF-8
measurement, CSV conversion, C210 enforcement, a C206→C210 grant, or runtime
behavior.
