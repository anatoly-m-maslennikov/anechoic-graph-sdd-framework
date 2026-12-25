import BehaviorTraits.use_declared_model

open FormalSpec

namespace ModelPreflightChecks

private structure Subject where
  project : String
  model : String
  population : String
  destination : String
  deriving DecidableEq

private inductive Rule where
  | instanceRule | formal | population
  deriving DecidableEq

private inductive Failure where
  | unavailable | population | stale
  deriving DecidableEq

private def plan (subject : Subject) : Except Failure (List Rule) :=
  match subject.model with
  | "canonical" => .ok [.instanceRule, .population]
  | "extended" => .ok [.instanceRule, .formal, .population]
  | _ => .error .unavailable

private def check (subject : Subject) (rule : Rule) : Except Failure Unit :=
  if rule == .population && subject.population == "duplicate" then .error .population else .ok ()

private def current (subject : Subject) : Except Failure Unit :=
  if subject.destination == "stale" then .error .stale else .ok ()

private def observed := checks_declared_model_before_dispatch plan check current

private def subject : Subject := ⟨"A", "extended", "g2", "candidate"⟩

private def expected : List (ModelPreflightEvent Subject Rule Failure) :=
  [.checked subject .instanceRule, .checked subject .formal, .checked subject .population,
    .rechecked subject, .dispatched subject]

example : observed subject expected := by rfl

example : ¬ observed subject (expected.erase (.checked subject .formal)) := by
  unfold observed checks_declared_model_before_dispatch
  decide

example : ¬ observed subject (expected.erase (.checked subject .population)) := by
  unfold observed checks_declared_model_before_dispatch
  decide

example : ¬ observed subject (.dispatched subject :: expected.dropLast) := by
  unfold observed checks_declared_model_before_dispatch
  decide

example : ¬ observed subject (expected ++ [.dispatched subject]) := by
  unfold observed checks_declared_model_before_dispatch
  decide

example : ¬ observed { subject with project := "B" } expected := by
  unfold observed checks_declared_model_before_dispatch
  decide

example : ¬ observed { subject with population := "g3" } expected := by
  unfold observed checks_declared_model_before_dispatch
  decide

example : let stale := { subject with destination := "stale" }
    observed stale [.checked stale .instanceRule, .checked stale .formal, .checked stale .population,
      .refused stale .stale] := by rfl

example : let duplicate := { subject with population := "duplicate" }
    observed duplicate [.checked duplicate .instanceRule, .checked duplicate .formal, .refused duplicate .population] := by rfl

example : let missing := { subject with model := "missing" }
    observed missing [.refused missing .unavailable] := by rfl

example : let base := { subject with model := "canonical" }
    observed base [.checked base .instanceRule, .checked base .population, .rechecked base, .dispatched base] := by rfl

end ModelPreflightChecks
