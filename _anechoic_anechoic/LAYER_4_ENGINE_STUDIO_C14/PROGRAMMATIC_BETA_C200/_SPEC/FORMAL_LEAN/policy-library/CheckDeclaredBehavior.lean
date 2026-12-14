import BehaviorTraits.keep_observable_behavior_within_its_authority

open Lean FormalSpec.DeclaredBehavior

def main : IO Unit := do
  let source ← (← IO.getStdin).readToEnd
  let checks : Array Check ←
    IO.ofExcept (Json.parse source >>= fromJson?)
  IO.println (toJson (checks.map verdict)).compress
