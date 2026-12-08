---
atom_family: TKT
atom_id: AN-T-4243
container:
  atom: AN-T-4215
priority: 2
context:
  template: code_spec_mismatch
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T21:04:56.995655+00:00'
---
## Summary

C115 query-log retention and Run completion differ from the Workbench Specs

## Claim

AN-S-1356@1 requires expiry on append and non-delaying log submission. AN-S-2242@8 requires 48-hour query-log retention. On fed69214, main.rs lines 103–145 and 485 use a bounded synchronous send and append without expiry; catalog.rs lines 58–87 and main.rs lines 474–475 filter the named reads, but main.rs line 479 publishes the unfiltered storage view. typed_publication/rebuild.rs lines 444–448 prunes only during the associated rebuild. This leaves a physical-retention gap, an unfiltered view disclosure to review, and a possible Run wait under writer backpressure.

## Work

Have the C115 history owner reconcile physical expiry, admitted SQL visibility, and non-delaying Run completion with the accepted Workbench contract. Preserve exact submitted SQL for explicitly admitted log reads, the seven log fields, and a separate Result and Save outcome. Verify actual admitted visibility and completion with owner evidence before claiming parity. Keep existing access grants and the one-error rule. Static findings give no runtime reproduction.