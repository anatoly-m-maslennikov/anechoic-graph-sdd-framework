---
atom_family: SPEC
atom_id: AN-S-5257
container:
  component: C9
tier: 2
context:
  template: manifest_transition_workflows
  lens: DOM/OCC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5257@1
state:
  status: archived
  version: 2
  updated_at: '2026-12-01T17:01:41+00:00'
---

## Summary

Declare Atom Status Transition Workflows

## Semantics

Bind a Workflow to an edge admitted by AN-S-5256. A Workflow determines
the domain effects. AN-S-5254 defines how to write the guarded file
operation, verify its effects, and report the result. Publish one
effective Workflow per edge in each admitted scope. Expand common
rules and specific scopes before binding. Choose the most specific
Workflow for the scope. Use the common Workflow when no specific one
applies. Reject competing Workflows at the same specificity.

Use an ordinary Status move only when the published Model explicitly
binds the edge to the default Workflow. Required effects for promotion,
replacement, and Epic containment must be present before the Tool
writes. A missing Workflow or required effect returns an error.

On SPEC Draft → Ready, preserve Active and archive the superseded
Ready revision. On SPEC activation or first Ticket publication,
archive eligible predecessors under AN-S-1846. A changed Summary
against the applicable same-ID predecessor requires a new ID at
Version 1. An inherited historical Relation alone preserves identity.

When a Draft Epic first publishes, advance its eligible Draft children
under the Model. Limit this effect to Epics and Sub-Epics. Leave
replacement Drafts for separate publication.
When operating on a Current Epic, affect only Current contained
Tickets. A close cancels unfinished Current descendant Tasks at each
depth under the closure edges. Preserve Complete, Draft, and Archived
descendants. Refuse Epic Archive with unfinished Current descendants.
On a new Epic ID, rebind only direct Current children and preserve
deeper Container links.

Ready → Draft and In Queue → Draft preserve Atom ID, Version, and
Updated At. Move the selected revision to its Draft destination.
Preserve any Active SPEC revision and any archived predecessor.
If another Draft already occupies the destination Revision reference,
return a collision error before writing, even with a different
filename. Preserve Version.

A queued Epic can return to Draft when its Current descendants that
must move can also return to Draft under the Model. Apply those moves
in the same operation. If any required move is refused, fail before
writing. Preserve existing Draft and archived descendants.

## Formal Manifest

```toml
[default]
effects = ["move_status"]

[workflows.spec.first_ready]
sources = ["draft"]
target = "ready"
effects = ["archive_superseded_ready", "preserve_active"]

[workflows.spec.publish]
sources = ["draft", "ready"]
target = "active"
effects = ["apply_replacement", "apply_summary_identity"]

[workflows.spec.return_to_draft]
sources = ["ready"]
target = "draft"
effects = ["move_to_draft", "preserve_active", "preserve_archived_predecessors"]

[workflows.ticket.publish]
sources = ["draft"]
targets = ["in_queue", "active"]
effects = ["apply_replacement", "apply_summary_identity"]

[workflows.epic.publish]
sources = ["draft"]
targets = ["in_queue", "active"]
effects = ["apply_replacement", "apply_summary_identity", "advance_eligible_draft_children"]

[workflows.ticket.return_to_draft]
sources = ["in_queue"]
target = "draft"
effects = ["move_to_draft", "preserve_archived_predecessors", "check_current_descendant_moves"]

[workflows.task.close]
sources = ["active"]
targets = ["done", "canceled"]
effects = ["cancel_unfinished_current_descendant_tasks"]

[workflows.task.archive]
sources = "all_nonfinal"
target = "archived"
effects = ["reject_unfinished_current_epic_descendants"]
```
