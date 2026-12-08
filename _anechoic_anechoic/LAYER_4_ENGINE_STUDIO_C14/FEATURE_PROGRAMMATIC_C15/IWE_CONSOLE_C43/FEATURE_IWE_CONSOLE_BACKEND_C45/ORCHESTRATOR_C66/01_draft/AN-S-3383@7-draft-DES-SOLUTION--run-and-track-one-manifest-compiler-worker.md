---
atom_family: SPEC
atom_id: AN-S-3383
container:
  component: C66
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3383@6
  ANSWERS:
  - AN-S-3315@11-draft
state:
  status: draft
  version: 7
  updated_at: '2026-12-03T02:05:21+00:00'
---

## Summary

Run and track one Manifest compiler Worker.

## Claim

### Prose Claim

In the Backend Runtime, start and track one owned compiler job. Bind its
scope before launch. The compiler's Lean and other subprocesses remain in
that scope or are covered by an explicit cancellation and join owned by
the compiler.

On exit, observe the outcome and reap the compiler before recording the
terminal run. On accepted stop, terminate and settle the job before
recording cancellation. On interruption, settle the same job before
recording failure and propagating the interruption. A job is settled when
the direct compiler is reaped and no owned subprocess remains live.
Record one terminal outcome. An accepted stop precedes cancellation.
A completion already recorded stays terminal.

### Formal Claim

```python
component_workflow(
    component='C66',
    action='manifest_compiler_worker_run',
    machine={
        'id': 'c66_manifest_compiler_worker_run',
        'initial': 'idle',
        'states': {
            'idle': {'on': {
                'worker_requested': {'target': 'starting', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger'}}},
            }},
            'starting': {'on': {
                'compiler_process_started': {'target': 'running', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'succeeded', 'target': 'C75'}}},
                'launch_failure_recorded': {'target': 'raise_worker_error', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'failed', 'target': 'C66'}}},
                'worker_request_rejected': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'running': {'on': {
                'terminal_run_recorded': [
                    {'target': 'return_result', 'guard': {'type': 'matchesTrace', 'params':
                        {'kind': 'effect', 'outcome': 'completed', 'target': 'C66'}}},
                    {'target': 'report_failure', 'guard': {'type': 'matchesTrace', 'params':
                        {'kind': 'effect', 'outcome': 'failed', 'target': 'C66'}}},
                ],
                'worker_stop_accepted': {'target': 'kill_for_stop', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger'}}},
                'worker_interrupted': {'target': 'settle_interruption', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'trigger'}}},
            }},
            'kill_for_stop': {'on': {
                'compiler_process_killed': {'target': 'settle_stop', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'succeeded', 'target': 'C75'}}},
            }},
            'settle_stop': {'on': {
                'compiler_job_settled': {'target': 'record_stop', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'succeeded', 'target': 'C66'}}},
            }},
            'settle_interruption': {'on': {
                'compiler_job_settled': {'target': 'record_interruption', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'succeeded', 'target': 'C66'}}},
            }},
            'record_interruption': {'on': {
                'terminal_run_recorded': {'target': 'raise_worker_error', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'failed', 'target': 'C66'}}},
            }},
            'record_stop': {'on': {
                'terminal_run_recorded': {'target': 'return_stopped_result', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'effect', 'outcome': 'cancelled', 'target': 'C66'}}},
            }},
            'return_stopped_result': {'on': {
                'compiler_result_returned': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'raise_worker_error': {'on': {
                'worker_error_raised': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'return_result': {'on': {
                'compiler_result_returned': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'completed'}}},
            }},
            'report_failure': {'on': {
                'compiler_result_returned': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
                'worker_error_raised': {'target': 'reported', 'guard': {'type': 'matchesTrace', 'params':
                    {'kind': 'output', 'outcome': 'failed'}}},
            }},
            'reported': {'type': 'final'},
        },
    },
)
```

## Details

Use AN-S-2686 for trace evidence.
