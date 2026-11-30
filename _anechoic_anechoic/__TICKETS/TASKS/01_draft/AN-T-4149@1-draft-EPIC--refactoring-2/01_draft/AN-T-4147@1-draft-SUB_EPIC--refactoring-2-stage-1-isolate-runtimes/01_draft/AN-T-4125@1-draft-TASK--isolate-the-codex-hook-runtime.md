---
atom_family: TKT
atom_id: AN-T-4125
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the Codex Hook Runtime

## Work

Isolate C49 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep the local Hook entry point and its event and result contracts.
Exercise an admitted Hook invocation.

## Runtime contract

AN-S-3052@11 declares C49 as a peer-closed Runtime at layer 2
under C15. Codex calls the installed `codex_hook.py` command for
`pre_tool_use`. The command reads the event from standard input
and returns one JSON result on standard output.

C49 can read the local Git worktree marker. It owns no persistent
state. Its Manifest declares zero Component imports and zero
outbound calls to Studio Runtimes.

## Verification

All 13 subprocess cases passed with Python's isolated mode and
site packages disabled. The installed command also passed from a
disposable directory with only the copied Hook script. It returned
the expected Project root and Codex session for an admitted event.

The exact C63 Local Release receipt is pending.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
