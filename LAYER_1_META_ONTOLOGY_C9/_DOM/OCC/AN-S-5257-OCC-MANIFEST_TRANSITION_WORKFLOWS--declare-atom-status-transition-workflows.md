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
  - AN-S-5257@3
state:
  status: active
  version: 4
  updated_at: '2026-12-01T17:35:54+00:00'
---

## Summary

Declare Atom Status Transition Workflows

## Semantics

Bind a Workflow to an edge admitted by AN-S-5256. A Workflow determines
the domain effects. AN-S-5254 defines how to write the guarded file
operation, verify its effects, and report the result. Publish one
effective Workflow per scope, operation, source Status, and target
Status. Entries in `workflows` bind direct edges. The explicit default
`move_status` applies to an admitted Task closure edge and performs
only that descendant's move. The parent Workflow plans the full closure.
Expand common rules and specific scopes before binding. Epic scope
includes Epic and Sub-Epic and is more specific than Task and Ticket.
Choose the most specific Workflow, or use the common Workflow.
Reject competing Workflows at the same specificity.

Use an ordinary Status move only when the published Model explicitly
binds the edge to the default Workflow. Required effects for promotion,
replacement, and Ticket containment must be present before the Tool
writes. A missing Workflow or required effect returns an error.

On SPEC Draft → Ready, preserve Active and archive the superseded
Ready revision. On SPEC activation or first Ticket publication,
resolve and archive predecessors under AN-S-1846. Compare the
authored Summary with each resolved same-ID predecessor. If any
differs, start the successor at Version 1 under a new Atom ID.

When an Epic with no prior Current revision first publishes, advance
eligible Draft descendants under the Model. Limit this effect to Epics
and Sub-Epics. Leave replacement Drafts for separate publication.
Plan child publications after their owners in the same batch.
If a Sub-Epic also expands its descendants, include each Revision
once in the batch and reject conflicting planned effects.
When a Ticket remains Current and its companion path changes, move
its Current descendants to the corresponding new paths. Apply the
same placement rule when a replacement takes over from a Current
Ticket with the same ID. When an Epic replacement receives a new ID,
move the Current descendants and rebind only its direct Current
children. Preserve deeper Container links. A path move preserves
Status, Version, and Updated At unless the Workflow changes them.
In Current Ticket containment, affect only Current contained Tickets.
When any Current Task moves to Done or Canceled, cancel its unfinished
Current descendant Tasks at every depth under the Task closure edges.
This applies to Tasks, Subtasks, Epics, and Sub-Epics. Preserve the
Statuses of Complete descendants. Refuse Archive of a Current Epic
with unfinished Current descendants. Retain the placement and authored Container of
Drafts and Archives in all Current containment operations. Preserve
the companion paths needed by retained carriers. Resolve descendants
by their authored Container links in the selected search mode. An
archival with no successor leaves retained children in their existing
companion paths.

Ready → Draft and In Queue → Draft preserve Atom ID, Version, and
Updated At. Move the selected revision to its Draft destination.
Preserve any Active SPEC revision and any archived predecessor.
If another Draft already occupies the destination Revision reference,
return a collision error before writing, even with a different
filename. Preserve Version.

When returning a queued Epic to Draft, require each unfinished Current
descendant to have an admitted return to Draft. Apply those moves in
the same operation. If any required move is refused, fail before
writing. Preserve Complete, Draft, and Archived descendants.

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
effects = ["apply_replacement", "apply_summary_identity", "rebind_current_children_on_epic_rekey", "advance_eligible_draft_descendants_on_initial_epic_publication"]

[workflows.ticket.return_to_draft]
sources = ["in_queue"]
target = "draft"
effects = ["move_to_draft", "preserve_archived_predecessors"]

[workflows.epic.return_to_draft]
sources = ["in_queue"]
target = "draft"
effects = ["move_to_draft", "preserve_archived_predecessors", "return_unfinished_current_descendants_to_draft"]

[workflows.task.close]
sources = ["active"]
targets = ["done", "canceled"]
effects = ["cancel_unfinished_current_descendant_tasks"]

[workflows.epic.archive]
sources = ["in_queue", "active", "done", "canceled"]
target = "archived"
effects = ["reject_unfinished_current_epic_descendants", "move_status"]
```
