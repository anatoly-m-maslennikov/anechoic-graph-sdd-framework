---
atom_family: SPEC
atom_id: AN-S-5313
container:
  component: C200
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: draft
  version: 8
  updated_at: '2026-12-26T00:00:00Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5313@7
---

## Summary

Declare API Backend — explicit Project selection and owner-routed Stage 1 tools

## Purpose

C206 is a resident request process. Each catalog or invocation names
an explicit Project selection; the existing C201 readiness boundary must report
the selected binding Ready before C206 exposes its catalog or routes a tool.

The Stage 1 public frontier is exactly three tools: C218 owns
`atom_lifecycle_create_update_atom` and `atom_lifecycle_change_atom_status`; C221
owns `query_run`. C206 routes each only through its declared owner interface.
It preserves the selected Project receipt, request exchange, typed response, and
owner settlement rather than synthesizing a replacement response. C206 does not
own a database, filesystem, background queue, watcher, startup, or cutover.
The Console is outside this Draft and no new public feature is introduced.

C221 `query_run` returns the complete internal matrix through its admitted
C209 read path. C206 has two distinct Backend method entries, without a client
delivery selector or a guessed external HTTP pathname. Both bind the existing
typed selected query to a private C201 scope receipt: it must match the actual
selected Project receipt and the C201 readiness predicate. Both accept only a
successful C221 provider envelope already checked for selected Project, scope,
provider, endpoint, and exchange.

The MCP entry measures the compact UTF-8 matrix: below 4096 bytes it returns
the unchanged owner reply; at 4096 bytes or more it invokes exactly one Draft
C210 selected-Project temporary-CSV port under
`.anechoic_tmp/query_results/<filename>.csv`, and returns exactly
`{"result_file":{"path":".anechoic_tmp/query_results/<filename>.csv","format":"csv"}}`
only after the matching scope, Project, exchange, path, format, and complete
receipt. A missing or nonmatching receipt is terminal. The IWE entry always
returns the same successful owner reply unchanged, regardless of size, and has
no writer parameter or file effect; it admits no fallback, reset, or replay.
It does not release or qualify Console in Stage 1. C206 has no direct
filesystem or database access: file work is only through C210 and database work
is only through adapters (apart from start/open). C207 is a thin relay of the
Backend MCP response. C218 lifecycle effects remain delegated through their
declared owner interfaces.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C206"
  parent := "C200"
  name := "API Backend"
  ordered := true
  layer := some 2
  viewpoint_whitelist := ["SWE"]
  order_number := some 6
  execution := some "Process"
```

## Formal Access

```lean
import C206

open FormalSpec Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

def access : Api.Access := releaseBackendAccess
```

## Formal Contract

```lean
import DraftC206SplitDeliveryIntegration

open FormalSpec Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
open Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate.DraftSplitDelivery

def process_lifecycle_role : String := "resident_request"

def releaseEndpoints : List (Api.ApcContract access) :=
  [releaseCatalog.toApcContract, releaseInvoke.toApcContract, releaseHealth.toApcContract]

/-- Draft method identities only: they deliberately do not fix public HTTP paths. -/
def draftInvokeMethodEntries : List BackendMethod := [.mcpInvoke, .iweInvoke]
```

## Formal Checks

```lean
import DraftC206SplitDeliveryIntegration
import ReleaseGatewayPeerChecks
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open DraftSplitDelivery

#guard requiredNames == [atom_lifecycle_create_update_atom.name,
  atom_lifecycle_change_atom_status.name, queryRun.name]
#guard (publicTools.filter admitsTool).map (·.publicName) == requiredNames
#guard releaseBackendAccess.imports.isEmpty
#guard releaseInvoke.calls.map (·.target) == [⟨"C201", "project_readiness"⟩,
  ⟨"C218", atom_lifecycle_create_update_atom.name⟩,
  ⟨"C218", atom_lifecycle_change_atom_status.name⟩, ⟨"C221", queryRun.name⟩]
#guard releaseInvoke.side_effects.declared.isEmpty
#guard releaseInvoke.delegated_effects == [.write_files]
#guard acceptsRoot sharedProject (some "/a") && !acceptsRoot sharedProject none
#guard draftInvokeMethodEntries == [.mcpInvoke, .iweInvoke]
#guard BackendMethod.mcpInvoke != BackendMethod.iweInvoke

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
```

The checks prove the current declared three-tool frontier, explicit
selected-root admission, C201 readiness call declaration, declared owner call
targets, C206's absence of direct imports and declared effects, and the two
unpromoted method identities. The Draft integration is pinned to
`DraftC206SplitDeliveryIntegration.lean` SHA-256
`a818a1de6fce585315c6e31a660b02ea0ceeb3f66a815e0f70283c8f819fc203`.

The current Active C210 `apply_file_effects` contract has neither a C206 caller
nor the temporary-CSV request/receipt type. Promotion therefore requires an
operator-approved, C210-owned narrow port and an explicit C206 admission; this
Draft creates neither. Runtime implementation, C207 relay behavior, queues,
watchers, startup, and cutover remain evidence gaps.
