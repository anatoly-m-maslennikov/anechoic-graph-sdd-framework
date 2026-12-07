# Validation Manifest

## Meaning

Model Validation checks declarations and reports a failed rule.
Real Validation states a condition on the instances or values governed by those declarations.

## Formal Manifest

```lean
inductive ValidationScope where
  | model | real

abbrev ValidationScope.Result : ValidationScope → Type
  | .model => Option String
  | .real => Prop

structure Validation (scope : ValidationScope) (Subject : Type u) where
  check : Subject → scope.Result

def Validation.require (condition : Bool) (issue : String) : ValidationScope.Result .model :=
  if condition then none else some issue
```

## Formal Validation

```lean
private def normalize_value (expression : Expr) : MetaM Expr := do
  let result ← Meta.Tactic.Cbv.cbvEntry expression
  return result.getResultExpr expression

private def resolve_reference (references : Array (Name × Expr)) (wanted : Expr) :
    MetaM (Option Name) := do
  let wanted ← normalize_value wanted
  for (name, reference) in references do
    if ← Meta.isDefEq reference wanted then
      return some name
  return none

```

```lean
theorem require_accepts_true (issue : String) :
    Validation.require true issue = none := rfl

theorem require_reports_false (issue : String) :
    Validation.require false issue = some issue := rfl
```

```lean
def check_manifest_value {Subject : Type u} (validation : Validation .model Subject)
    (value : Subject) (origin : String) : IO Unit := do
  if let some issue := validation.check value then
    throw (IO.userError s!"{origin}: {issue}")
```
