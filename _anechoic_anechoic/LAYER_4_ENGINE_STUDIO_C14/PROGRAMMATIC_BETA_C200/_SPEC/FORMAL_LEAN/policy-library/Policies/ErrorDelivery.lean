import FormalSpecBackend

namespace FormalSpec

-- Every reported error is returned, with earlier warnings preserved.
theorem Graph.error_is_returned
    (perform : {output : Type} → Endpoint output → Observation output Error Warning Effect)
    (endpoint : Endpoint Value) (next : Value → Graph Endpoint Effect)
    (warnings local_warnings : List Warning) (errors : Errors Error)
    (prior_effects local_effects : List Effect)
    (observed : perform endpoint = ⟨.error errors, local_warnings, local_effects⟩) :
    (.call endpoint next : Graph Endpoint Effect).run perform warnings prior_effects =
      ⟨⟨errors.to_list, warnings ++ local_warnings⟩, prior_effects ++ local_effects⟩ := by
  simp [Graph.run, observed]

end FormalSpec
