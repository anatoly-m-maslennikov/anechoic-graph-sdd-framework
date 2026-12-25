import BehaviorTraits.match_observable_effects_to_the_contract

open Lean FormalSpec.DeclaredBehavior

def main : IO Unit := do
  let source ← (← IO.getStdin).readToEnd
  let checks : Array Check ←
    IO.ofExcept (Json.parse source >>= fromJson?)
  IO.println (toJson (checks.map verdict)).compress
