---
atom_family: TKT
atom_id: AN-T-4505
container:
  atom: AN-T-4499
priority: 2
context:
  template: task
  label: Task
state:
  status: done
  version: 1
  updated_at: '2026-12-08T22:51:33.001731+00:00'
---

## Summary

Measure token savings on matched coding tasks

## Work

Run paired baseline and automated sessions with the same revision, Ticket, model settings, and acceptance gates. Record input, cached input, output, tool calls, elapsed time, and acceptance outcomes.

## Evidence

The final pair used gpt-6.1-sol at low effort in fresh read-only
sessions. Both saw the same synthetic QA failure and passed the same
exact response check. Each made one tool call.

- Verbose. 40,776 input tokens, 19,584 cached, 91 output, 7.706 seconds.
- Compact. 39,453 input tokens, 19,584 cached, 77 output, 10.757 seconds.

The first compact trial used an extra log read and more input tokens.
A follow-up exposed a mismatch between exception type and reason. The
final compact result gives the two fields separately. Automatic approval
declined the Project-derived log trial. The synthetic measurements are
limited to this fixture.
