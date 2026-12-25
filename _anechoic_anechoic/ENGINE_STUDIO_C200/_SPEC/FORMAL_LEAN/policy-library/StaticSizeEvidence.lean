import Lean
import ProgrammaticModuleBounds
import ProgrammaticUnitBounds

/-! Review resolved measurements against the pinned Current Policy claims.
    This verifier does not count the source text or select Studio Policy Atoms. -/
namespace StaticSizeEvidence

open Lean

inductive Rule where
  | moduleSize
  | unitSize
  deriving DecidableEq, FromJson

structure Binding where
  rule : Rule
  atomRevision : String
  atomDigest : String
  checkerDigest : String
  scope : String
  sourceDigest : String
  deriving DecidableEq, FromJson

structure UnitMetrics where
  statements : Nat
  nesting : Nat
  parameters : Nat
  deriving FromJson

inductive Measurement where
  | moduleStatementCount (statements : Nat)
  | unitMetrics (metrics : UnitMetrics)
  deriving FromJson

inductive Verdict where
  | satisfied
  | violation
  | unverified
  deriving ToJson

def review (expected observed : Binding) (measurement : Option Measurement) : Verdict :=
  if expected != observed then .unverified
  else match expected.rule, measurement with
  | .moduleSize, some (.moduleStatementCount n) =>
    if ProgrammaticModuleBounds.conforms n then .satisfied else .violation
  | .unitSize, some (.unitMetrics m) =>
    if ProgrammaticUnitBounds.conforms m.statements m.nesting m.parameters then .satisfied else .violation
  | _, _ => .unverified

end StaticSizeEvidence
