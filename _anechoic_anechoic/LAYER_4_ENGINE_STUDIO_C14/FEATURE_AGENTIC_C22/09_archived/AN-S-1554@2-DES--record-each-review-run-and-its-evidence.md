---
atom_family: SPEC
atom_id: AN-S-1554
container:
  component: C22
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 2
  updated_at: 2026-10-30 03:53:02 +0400
---
## Summary

Record each review Run and its evidence

## Claim scope

evidence produced by the prompt Implementation for an Operator-authorized RMED Atoms Base Revise Run.

## Claim

The Implementation **must** provide a full traceable Run record, including partial, blocked, **and** empty Runs, through **both**:

- its Markdown report; **and**
- correlated shared Project Journal Records.

## Details

- The full report retains **all** of the following:
  - requested **and** selected scope;
  - source **and** rule bindings;
  - **all** per-Atom check evidence;
  - findings;
  - correction dispositions;
  - pending work;
  - blockers; **and**
  - actual outcome.
- The Journal records actual execution Events with the same Run ID **and** report reference. The report presents the saved review evidence; it does **not** establish another Journal **or** independently authored source of Events.
- Evidence-recording failures remain explicit alongside saved work. Successful checks **or** fixes do **not** prove that a report write **or** Journal append succeeded.
- The existing review Workflow owns the required operations. This Goal defines the evidence those operations must produce; it does not define another Workflow.
