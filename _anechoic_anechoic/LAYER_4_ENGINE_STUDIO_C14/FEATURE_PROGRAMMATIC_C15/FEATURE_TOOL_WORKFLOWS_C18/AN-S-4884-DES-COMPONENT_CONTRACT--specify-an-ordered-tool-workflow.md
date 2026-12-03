---
atom_family: SPEC
atom_id: AN-S-4884
container:
  component: C18
tier: 0
context:
  template: component_contract
  lens: DES
relations:
  ANSWERS:
  - AN-S-3057@9
state:
  status: active
  version: 2
  updated_at: '2026-12-03T17:41:47.401419+00:00'
---
## Summary

Specify an ordered Tool Workflow.

## Claim

### Formal Claim

```lean
namespace C18Sequence

inductive Result where
  | applied | noOp | failed | uncertain
  deriving DecidableEq, Repr

inductive Terminal where
  | completed | ownerRefused | failed | uncertain
  deriving DecidableEq, Repr

structure Evidence where
  target : String
  sourceAndPermissionBound : Bool
  result : Result
  deriving DecidableEq, Repr

structure Report where
  terminal : Terminal
  observed : List (String × Result)
  untouched : List String
  deriving DecidableEq, Repr

/-- The caller supplies the order. Each observation belongs to one admitted Action. -/
inductive Sequence : List String → List Evidence → Report → Prop where
  | complete : Sequence [] [] ⟨.completed, [], []⟩
  | advance (admitted : event.sourceAndPermissionBound = true)
      (continues : event.result = .applied ∨ event.result = .noOp)
      (tail : Sequence remaining evidence report) :
      Sequence (event.target :: remaining) (event :: evidence)
        {report with observed := (event.target, event.result) :: report.observed}
  | fail (stops : event.result = .failed) :
      Sequence (event.target :: remaining) [event]
        ⟨.failed, [(event.target, .failed)], remaining⟩
  | uncertain (admitted : event.sourceAndPermissionBound = true) (stops : event.result = .uncertain) :
      Sequence (event.target :: remaining) [event]
        ⟨.uncertain, [(event.target, .uncertain)], remaining⟩

/-- Owner resolution and its refusal precede any Action evidence. -/
def conforms (ownerCount : Nat) (plan : List String) (evidence : List Evidence)
    (report : Report) : Prop :=
  if ownerCount = 1 then Sequence plan evidence report
  else evidence = [] ∧ report = ⟨.ownerRefused, [], plan⟩

theorem report_covers_plan (h : Sequence plan evidence report) :
    report.observed.map Prod.fst ++ report.untouched = plan := by
  induction h with
  | complete => rfl
  | advance _ _ _ ih => simp [ih]
  | fail => rfl
  | uncertain => rfl

theorem report_records_actual_outcomes (h : Sequence plan evidence report) :
    report.observed = evidence.map (fun event => (event.target, event.result)) := by
  induction h with
  | complete => rfl
  | advance _ _ _ ih => simp [ih]
  | fail stopped => simp [stopped]
  | uncertain _ stopped => simp [stopped]

theorem always_respects_order_and_retains_observations (h : Sequence plan evidence report) :
    evidence.map Evidence.target ++ report.untouched = plan := by
  have outcomes := report_records_actual_outcomes h
  have order := report_covers_plan h
  simpa [outcomes, List.map_map, Function.comp_def] using order

theorem completion_consumes_plan (h : Sequence plan evidence report)
    (complete : report.terminal = .completed) : report.untouched = [] := by
  induction h with
  | complete => rfl
  | advance _ _ _ ih => exact ih complete
  | fail => cases complete
  | uncertain => cases complete

theorem nonunique_owner_dispatches_nothing (different : ownerCount ≠ 1)
    (h : conforms ownerCount plan evidence report) :
    evidence = [] ∧ report = ⟨.ownerRefused, [], plan⟩ := by
  simpa [conforms, different] using h

theorem terminal_action_is_last (h : Sequence plan (event :: evidence) report)
    (stopped : event.result = .failed ∨ event.result = .uncertain) : evidence = [] := by
  cases h with
  | advance _ continues _ =>
      rcases stopped with stopped | stopped <;> rw [stopped] at continues <;> simp at continues
  | fail => rfl
  | uncertain => rfl

theorem completion_requires_admitted_first_action (h : Sequence plan (event :: evidence) report)
    (completed : report.terminal = .completed) : event.sourceAndPermissionBound = true := by
  cases h with
  | advance bound _ _ => exact bound
  | fail => cases completed
  | uncertain => cases completed

end C18Sequence
```

## Semantics

A refusal or failure stops later work. An uncertain Action keeps its own
outcome so a caller can distinguish it from a confirmed failure.
