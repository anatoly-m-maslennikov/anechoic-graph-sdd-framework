import AutoformRust.C202WriteStatementCount
import DbAdapter

open Aeneas Aeneas.Std
open Anechoic.Programmatic.Endpoint

/-- The translated Rust helper agrees with the actual DB arity rule on every
    `u32`, for both values of the already-admitted internal batch grant. -/
theorem c202_write_arity_agrees (count : U32) (internalGrant : Bool) :
    c202_write_statement_count.write_statement_count_allowed count internalGrant =
      .ok (writeStatementCountAllowed count.val internalGrant) := by
  by_cases h0 : (count : Nat) = 0 <;> by_cases h1 : (count : Nat) = 1 <;>
    simp [c202_write_statement_count.write_statement_count_allowed,
      writeStatementCountAllowed, UScalar.eq_equiv, h0, h1]
  have nonzero : ((count : Nat) != 0) = true := bne_iff_ne.mpr h0
  have notOne : ((count : Nat) == 1) = false := beq_eq_false_iff_ne.mpr h1
  rw [nonzero, notOne]
  rfl

open c202_write_statement_count (write_statement_count_allowed)

example : write_statement_count_allowed 0#u32 false = .ok false := by rw [c202_write_arity_agrees]; rfl
example : write_statement_count_allowed 0#u32 true = .ok false := by rw [c202_write_arity_agrees]; rfl
example : write_statement_count_allowed 1#u32 false = .ok true := by rw [c202_write_arity_agrees]; rfl
example : write_statement_count_allowed 1#u32 true = .ok true := by rw [c202_write_arity_agrees]; rfl
example : write_statement_count_allowed 2#u32 false = .ok false := by rw [c202_write_arity_agrees]; rfl
example : write_statement_count_allowed 2#u32 true = .ok true := by rw [c202_write_arity_agrees]; rfl

#print axioms c202_write_arity_agrees
