import Lean

open Lean

inductive Carrier where
  | source | destination | predecessor (index : Nat) | archive (index : Nat)
  | unrelated
  deriving DecidableEq, BEq

inductive Step where
  | check
  | create (target : Carrier)
  | remove (target : Carrier)

def Step.target : Step → Option Carrier
  | .check => none
  | .create target | .remove target => some target

-- Contract endpoint. AN-S-1846@7 limits activation to the selected
-- revision, its derived destination, and the admitted predecessors.
namespace Contract
def permits (admitted : List Carrier) (step : Step) : Bool :=
  step.target.all admitted.contains
end Contract

abbrev State := Carrier → Bool

def Step.apply (step : Step) (before : State) : State :=
  match step with
  | .check => before
  | .create target => fun path => if path == target then true else before path
  | .remove target => fun path => if path == target then false else before path

-- Solution endpoint. Check the immediate error return for the
-- recoverable file batch specified in AN-S-1846@7.
namespace Solution
def preservesOnFailure (paths : List Carrier) (before after : State) : Bool :=
  paths.all fun path => before path == after path
end Solution

def failures (paths : List Carrier) (initial : State) :
    List Step → Nat → State → List Nat
  | [], _, _ => []
  | step :: tail, index, state =>
    let rest := failures paths initial tail (index + 1) (step.apply state)
    if Solution.preservesOnFailure paths initial state then rest else index :: rest

def admitted : List Carrier :=
  [.source, .destination, .predecessor 0, .archive 0, .predecessor 1, .archive 1]

def initial (path : Carrier) : Bool :=
  [.source, .predecessor 0, .predecessor 1, .unrelated].contains path

def report (steps : List Step) : Json :=
  Json.mkObj [
    ("failures", toJson (failures (.unrelated :: admitted) initial steps 0 initial)),
    ("outsideScope", toJson ((steps.zipIdx.filter fun (step, _) =>
      !Contract.permits admitted step).map Prod.snd))
  ]

example : Contract.permits admitted (.remove .unrelated) = false := by decide
example : failures admitted initial [.check] 0 initial = [] := by decide
example : failures admitted initial [.remove (.predecessor 0), .check]
    0 initial = [1] := by decide
