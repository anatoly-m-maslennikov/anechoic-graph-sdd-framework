import FormalSpecBackend

namespace FormalSpec

inductive ErrorClass where
  | invalid_input
  | internal_error
  deriving DecidableEq

def ErrorClass.http : ErrorClass → Nat × String
  | .invalid_input => (400, "invalid_input")
  | .internal_error => (500, "internal_error")

structure ErrorPolicy (Error : Type) where
  invalid_input : Error → Prop
  classify : Error → ErrorClass
  invalid_http : ∀ error, invalid_input error → (classify error).http = (400, "invalid_input")
  internal_http : ∀ error, ¬ invalid_input error → (classify error).http = (500, "internal_error")

end FormalSpec
