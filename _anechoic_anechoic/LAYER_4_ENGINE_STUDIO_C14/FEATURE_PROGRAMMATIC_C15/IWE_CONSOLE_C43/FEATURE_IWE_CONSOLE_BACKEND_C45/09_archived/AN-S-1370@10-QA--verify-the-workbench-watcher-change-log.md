---
atom_family: SPEC
atom_id: AN-S-1370
container:
  component: C45
tier: 6
context:
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: 2026-11-09 21:15:45 +0400
---

## Summary

Verify the Workbench watcher change log

## Claim

### Prose Claim

With the existing server `watchdog` Observer observing only a selected repository `control_root`, verify that the file and DuckDB table retain the same technical event rows:

| Case | Expected result |
| --- | --- |
| A selected source file is added, modified or deleted | One corresponding `create`, `update` or `remove` record with the appropriate new or old repository-relative path. |
| A native `on_moved(src_path, dest_path)` callback changes the basename in the same parent | One `rename` record with the callback's old and new paths. |
| A native `on_moved(src_path, dest_path)` callback changes the parent | One `move` record with the callback's old and new paths, even when the basename also changes. |
| A native move enters or leaves the watched `control_root` | Entering produces `create` with `new_path`; leaving produces `remove` with `old_path`. |
| A native callback reports a selected directory create, move or remove | Record the observed directory operation and refresh the index; do not record directory modification noise. |
| An add/delete pair occurs without a native move callback | Do not promote the pair to `rename` or `move`. |
| A change occurs outside the selected repository source folder | No change-log row. |
| A grouped watcher batch contains several observations | Preserve each observed operation; do not invent a Workflow or business Journal record. |
| An event is older than 48 hours | The existing owner event-consumption loop's short wait timeout, including while idle on the same owner thread, removes it from both the NDJSON file and `change_log`; no stale copy remains queryable after cleanup. |
| The 100,000-row cap is exceeded | Remove the oldest events from both stores until the same retained set has at most 100,000 rows. |
| The owner restarts or performs a full reread | Reread retained log rows, preserve still-live events, and apply the same 48-hour TTL and 100,000-row cap. |
| The watcher is idle | The existing owner event-consumption loop's short wait timeout performs cleanup on the same owner thread; no separate watcher service, Workflow scheduler, retry or recovery path is started. |
| A source or log write fails | Keep the existing error boundary; do not create an `error` event row or Journal entry. |

Run a real Docker end-to-end check on a bind-mounted temporary repository and selected `control_root`. Perform actual file creation, modification, same-parent rename, parent-changing move, and selected-directory move operations while the Observer is running; verify native callback paths, observed directory create/move/remove handling, and matching file/table rows. Keep the owner idle through the event-consumption loop's short wait timeout and verify 48-hour expiry in both stores using the real runtime path. Do not fabricate paired add/delete events or call an internal callback directly.

Verify that `change_log` is not used as an `atoms`/`scope_units` source, graph vertex or Relation fact, and that the delivered columns are limited to `observed_at`, `operation`, `old_path` and `new_path`.

Seed approximately 5,000 actual Atom source files before the Docker watcher starts, assert the indexed workload size, and reuse that one fixture for the existing mutations and latency measurements. Verify a child Atom created inside a newly host-created nested folder becomes query-visible too. For each file mutation exercised by the Docker E2E test, report elapsed milliseconds from immediately before the filesystem operation until a query returns the matching Atom version and path, or confirms its absence after removal. Include the operation and number of observations. Measure create, edit, host and native rename/move, and entry/exit across the watched boundary. Event-log visibility alone is not index visibility.

The performance gate is enforceable on the controlled Docker fixture. Use one 5,000-Atom background inventory and a controlled 500-file mutation set. Emit structured metrics before each assertion: fixture size, runtime image/context, operation, completed item count, elapsed time, and bulk throughput. The metric clock starts immediately before the first publication or filesystem mutation and stops only after the exact expected result is query-visible; it must not use LIMIT or count SQL-write time alone. A result counts as visible only when every expected row has the exact ID, version, path, Header.Container and required direct and derived Relation facts; counts alone do not pass. Throughput for the 500-file cases is 500 divided by that elapsed time, not an average of single-file latencies.

The hard limits are: each ordinary single-Atom mutation <=1.5 seconds; 500-file burst add <=15 seconds; 500-file move with every affected Header.Container changed <=30 seconds; 500-file batch update <=15 seconds; 500-file filename rename with Header carrier metadata updated <=30 seconds; combined 500-file filename rename and Header/content update <=30 seconds; and 500-file delete <=15 seconds. A run fails on any limit violation. The observation/polling timeout is separate and may be longer; no environment variable may disable or raise these hard limits. Run the gate once per invocation and report the structured metrics before failures. State timing overhead and distinguish the controlled fixture from the real repository; preserve correctness deadlines.

Verify normal batches append and INSERT additions without rewriting prior file bytes or deleting/reinserting retained table rows. Preserve equal-field duplicate events. Verify TTL/cap cleanup leaves identical retained file/table rows and restart rehydrates them.

Use deterministic seeded pseudorandom data within valid Atom structure: varied Header values and Markdown Claims, stable predictable IDs for the oracle, and representative direct and derived Relations. Filename rename preserves Summary and Atom ID; its Header carrier metadata must match the new filename/path. Test rename-only and rename plus content/Header updates separately.
