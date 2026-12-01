---
atom_family: SPEC
atom_id: AN-S-5256
container:
  component: C9
tier: 2
context:
  template: manifest_allowed_transitions
  lens: DOM/OCC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5256@3
state:
  status: active
  version: 4
  updated_at: '2026-12-01T17:35:54+00:00'
---

## Summary

Declare allowed Atom Status transitions

## Semantics

This Ontology Manifest defines the base allowed edges and final Statuses
for Atom Revisions. The Continuant Model supplies each scope and Status
value. The Formal Model Engine publishes each admitted edge by Atom
family, Template scope, operation, source Status, and target Status in
one Project generation. Project Config Atoms can supply rules for
admitted scopes and Statuses.

Apply common Ticket edges to each admitted Ticket scope. Task includes
Epic and Sub-Epic. Resolve Issue Templates and distinguish standalone
Ticket Assets from contained Ticket Assets. A Status declaration alone
adds no transition. The direct Tools admit SPEC and TKT scopes.

Expand common edges and Archive for each admitted scope. Publish one
row for each distinct edge, including its operation. Only a direct edge
admits an external Change Atom Status request. The Task closure
operation admits descendant moves only within an accepted close of
a Current Task, including an Epic or Sub-Epic.
Validate the effective set after applying
Project Config rules. Reject unknown scopes or Statuses, any outgoing
edge from a final Status, and any incoming edge to Draft beyond the
two declared returns.

Archived is final. Allow Archive from each admitted nonfinal Status.
Reject outgoing edges from Archived. The only incoming edges to Draft
are SPEC Ready → Draft and Ticket In Queue → Draft. Create, Revise, and
Copy create new Draft Revisions without a Status transition. A missing
edge causes an error. AN-S-5257 governs the effects of admitted edges.

## Formal Manifest

```toml
[statuses]
final = ["archived"]

[archive]
sources = "all_nonfinal"
target = "archived"

[direct.spec]
draft = ["ready", "active"]
ready = ["active", "draft"]

[direct.ticket]
draft = ["in_queue", "active"]
in_queue = ["active", "draft"]

[direct.task]
active = ["done", "canceled"]
done = ["active"]
canceled = ["active"]

[direct.issue]
active = ["resolved", "canceled"]

[direct.standalone_ticket_asset]
active = ["done", "resolved", "canceled"]

[task_closure.task]
in_queue = ["canceled"]
active = ["canceled"]
```
