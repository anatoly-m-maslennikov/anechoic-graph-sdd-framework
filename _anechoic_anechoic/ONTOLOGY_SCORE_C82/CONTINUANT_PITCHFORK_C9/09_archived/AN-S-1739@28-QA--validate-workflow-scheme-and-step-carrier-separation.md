---
atom_family: SPEC
atom_id: AN-S-1739
container:
  component: C9
tier: 4
context:
  viewpoint: QA
state:
  status: "archived"
  version: 28
  updated_at: "2026-11-25T20:14:07.898324+00:00"
---
## Summary

Validate Workflow scheme and Step carrier separation

## Claim

### Prose Claim


Workflow representation; Step Carrier separation.


the Workflow representation Evaluation **must** reject a Carrier arrangement that duplicates definition authority **or** derives execution order from storage order.

## Details

- require exactly one Step Kind from Input, Execution and Decision, independently of Agentic Step Execution Context. Accept omitted Inputs and fixed parameters; check declared outputs and passed bindings, including logical switches, against their contracts.

- require exactly one Workflow Claim Mermaid Scheme and at most one Step Claim Mermaid Scheme. Accept a diagram that repeats the complete self-sufficient Claim text; reject a Claim whose text depends on the diagram for its specification. Accept a Workflow without a flow table when its text already supplies the complete graph information.

- a graph references separate Step Atoms; **every** leaf Step RUNS **`=1`** Action **or** Workflow. A referenced Action is carried outside the entire Workflow **and** Step directory tree; a called Workflow retains its separate identity and reference. A containing Step contains **`1+`** leaf Substeps and RUNS neither an Action nor a Workflow. A leaf Step's bindings use only previous Step outputs, enclosing Workflow Run input, or values fixed by that Step. Two leaf Steps may reuse the same Action with different inputs **without** copying its behavior: accept.
- place the Workflow Markdown Carrier beside an optional same-stem Directory Carrier containing its separate Step Markdown Carriers, **or** leave the Workflow **and** Steps separately addressable: retain the same graph meaning.
- place a Step Markdown Carrier beside its optional same-stem Directory Carrier containing its leaf Substep Markdown Carriers: accept. require the matching sibling Markdown Carrier for **every** Step directory; reject a missing **or** mismatched sibling. A Substep directory or another nested Step directory is not admitted by this layout.
- reorder files **or** folder navigation **without** changing the graph: retain the declared execution order.
- copy Step bindings into the graph, copy Action behavior into a Step, introduce an unresolved Step reference, **or** create another Workflow identity for the folder: reject.
- **when** using a folder-backed Workflow, require **`=1`** sibling Workflow Markdown Carrier with the same filename stem **and** separately carried Step Atoms inside the Directory Carrier; reject a missing **or** mismatched sibling, a second Workflow definition **or** an Action Atom Carrier anywhere inside the directory tree, **or** a folder that silently becomes their owning Scope Unit.
- derive a Step Relation, execution inheritance, **or** execution order from folder nesting instead of the declared graph **and** Step bindings: reject.
- move a Workflow **or** Step Directory Carrier **without** a Status-change request: retain the graph **and** carried Step and Substep Status values. read each Step and Substep's own Status; reject read-time inference from its parent **or** path.
- change a Workflow **or** containing Step parent's Status to an admitted value: require independent single-Atom Actions for that parent **and** the latest Revision of every contained Step and Substep under CA-R-1521: a Workflow's direct Steps and their direct leaf Substeps, or a Step's direct leaf Substeps. check each Atom's own model; reject an invented target value **or** a multi-target Action.
- include Draft, Active **and** Archived transitions admitted by the selected model; require the same requested Status for **all** contained latest Step and Substep Revisions. leave separately placed referenced Steps **and** Actions outside the tree unchanged.
- retain the Workflow-to-Step-to-Substep descendants inside the parent Carrier tree, including Archived placement under CA-D-466 **and** CA-D-289. preserve exact bytes, Version **and** Status of older archived Revisions; reject their inclusion as cascade targets **or** their metadata rewrite. no migration of legacy `archive/` trees is implied.
