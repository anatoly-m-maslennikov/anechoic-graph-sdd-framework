---
atom_family: TKT
atom_id: AN-T-4229
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4229@1
state:
  status: canceled
  version: 2
  updated_at: '2026-12-03T17:52:33.984204+00:00'
---
## Summary

Bind the formal Backend and MCP catalogs to the exposed Tools

## Finding

AN-S-3044@83 declares C116 Tool REST for MCP discovery and invocation. AN-S-3366@7 still points to archived AN-S-3191@5 and models the completed call against C45. AN-S-5301@1 declares the C116 catalog but its formal claim does not yet compare published descriptors with the admitted catalog. The connected integration inventory is available. It does not carry a matched C116 catalog, C21 tools/list, and accepted candidate receipt.

## C21 review

AN-S-1378@25-draft verifies exact Tool descriptions and input schemas for one admitted candidate, Project, instance, mode, caller scope, and registry revision. It uses separate operation and result-contract evidence. AN-S-3191@7-draft and AN-S-3366@8-draft preserve C116 as the immediate MCP hop. Keep the declared Current compatibility dispatch behind that API.

Check all six named discovery and execution-observation Tools in AN-S-1549@14 against the matched catalogs. The connected integration did not advertise them. Keep only confirmed Tools in that Spec. Review the older C91 and direct C45 Solution Drafts against the accepted C116 authority. AN-T-4233 owns capability negotiation and refresh evidence.

## Done when

On the exact accepted candidate and the same Project, mode, and caller scope, compare C45 admission and dispatch, the C116 catalog, and C21 discovery. Verify exact public Tool names, operation binding, and request/result contracts. Limit C21 to the admitted Backend subset and bind the formal MCP workflow to the actual C116 hop. Keep C45 dispatch and C116 mediation. Resolve the exact Solution lineage and keep legacy aliases only where that accepted scope exposes them. Coordinate AN-T-4191 and AN-T-4228 so the retired lifecycle entries and dedicated Subject lookup do not reappear.