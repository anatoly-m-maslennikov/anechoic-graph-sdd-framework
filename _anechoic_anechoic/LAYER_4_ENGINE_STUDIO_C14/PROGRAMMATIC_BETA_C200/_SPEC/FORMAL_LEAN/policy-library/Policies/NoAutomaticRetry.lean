import FormalSpecBackend

namespace FormalSpec

-- After a reported error, the result is independent of the continuation.
theorem Graph.failure_does_not_continue
    (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (endpoint : Endpoint Value) (left right : Value → Graph Endpoint Effect)
    (errors : Errors Error) (warnings : List Warning) (effects : List Effect)
    (reported : (perform endpoint).result = .error errors) :
    (.call endpoint left : Graph Endpoint Effect).run perform warnings effects =
      (.call endpoint right : Graph Endpoint Effect).run perform warnings effects := by
  simp [Graph.run, reported]

end FormalSpec
