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
  status: active
  version: 3
  updated_at: '2026-12-24T18:50:20Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5371@2
---

## Summary

invoke_tool

## Purpose

Dispatch a registered Tool and return the owner's outcome. Require the
explicit, authenticated Ready Project binding before choosing the owner.

For Beta Local Release, admit one query owner route: the checked
C221 `query_run` contract, with the same admitted request, inline reply,
and correlation. C221 executes read-only SQL. No query Result is retained,
and C206 acquires neither a database handle nor storage authority. Do not expose other C221 operations or
resolve ownership from a caller-supplied tool alias. Preserve the existing
two C218 routes and their owner-settled file effects.

The same release tool inventory must drive catalog and invocation. Verify
exact owner/caller, request and reply types, and delegated effects through
C207 and C206 before promotion. Unconfirmed settlement must not be replayed
or reported as success. A missing route must not fall back to Current.

The formal blocks below bind invocation to the release gateway contract and Solution. `ReleaseGatewayPeerChecks.lean`
checks typed C201 readiness, both C218 calls, and C221's no-write query.
`ReleaseCandidateRoutingChecks.lean` checks the exact three-tool catalog,
scoped selection, and correlated inline reply. Both transports must preserve
owner failure or unknown settlement. These checks do not grant runtime storage or database authority.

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
def access : Api.Access := releaseBackendAccess
```

## Formal Contract

```lean
def invoke_tool : Api.HttpContract access := releaseInvoke
```

## Formal Solution

```lean
@[endpoint]
def invoke_tool (context : BackendContext) (input : InvokeRequest) (delegation : EndpointGrant)
    (ports : OwnerPorts) (trace : String) : InvocationReply :=
  invoke context input delegation ports trace
```
