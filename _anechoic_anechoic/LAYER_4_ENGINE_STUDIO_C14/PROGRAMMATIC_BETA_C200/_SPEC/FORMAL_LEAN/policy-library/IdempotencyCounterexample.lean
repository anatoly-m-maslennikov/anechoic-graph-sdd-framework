-- From state 0, adding 1 twice produces 2. Adding it once produces 1.
theorem adding_is_not_idempotent :
    ¬ ∀ initial first later : Nat, first = later →
      initial + first + later = initial + first := by
  intro preserves_state
  have impossible := preserves_state 0 1 1 rfl
  exact (by decide : (2 : Nat) ≠ 1) impossible
