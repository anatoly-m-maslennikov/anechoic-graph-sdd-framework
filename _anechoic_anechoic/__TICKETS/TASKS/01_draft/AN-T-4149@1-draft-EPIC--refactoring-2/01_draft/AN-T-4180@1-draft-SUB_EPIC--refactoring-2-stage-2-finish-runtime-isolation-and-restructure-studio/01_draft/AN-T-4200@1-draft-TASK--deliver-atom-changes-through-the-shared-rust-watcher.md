---
atom_family: TKT
atom_id: AN-T-4200
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T15:04:28.878791+00:00'
---
## Summary

Deliver Atom changes through the shared Rust watcher

## Work

After AN-T-4182 and the accepted AN-T-4190 DB Kernel Beta source, adapt the existing Rust notify watcher to emit Project-relative source changes. Use one watcher Runtime implementation for both loaders, hosted through the existing C45 lifecycle. Keep separate watch registrations and event scopes per Project.

Use the existing C45 dispatch to call the Rust Atom loader. Preserve the loader contract from capture through RW and Project staging. The watcher reports source changes and coverage gaps. It holds no DB write grant.

Integrate C45 with the accepted DB Kernel Beta contract while keeping the Current Kernel alongside it. Keep Kernel admission, transactions and server authority in AN-T-4190. Keep watcher delivery, coverage recovery and client integration in this Task.

Reuse existing event filtering and mount behavior. Preserve rename pairs, directory moves, batching and missed-event recovery.

## Definition of Done

- Verify watched add, edit, rename, move and delete through Atom staging in two mounted Projects. Verify restart reconciliation, excluded paths, and no cross-Project effects.
- Verify two authorized public clients can read the last admitted Project generation while Archive or loader work is prepared and during failed publication and recovery. Verify serialized writes, Project isolation, retained results, paging and Graph behavior under their governing contracts.
- Verify the Rust watcher is the event source in the host and packaged Studio paths.
- Record the exact source and successful C63 Local Release receipt.
