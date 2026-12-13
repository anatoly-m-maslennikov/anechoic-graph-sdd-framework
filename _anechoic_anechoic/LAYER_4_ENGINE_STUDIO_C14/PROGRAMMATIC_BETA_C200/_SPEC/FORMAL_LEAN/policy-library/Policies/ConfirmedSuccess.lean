import FormalSpecBackend

namespace FormalSpec

def Graph.has_effect_evidence (on_success : {output : Type} → Endpoint output → List Effect)
    (observed : List Effect) : Graph Endpoint Effect → Prop
  | .finish effects => ∀ effect ∈ effects, effect ∈ observed
  | .call endpoint next => ∀ output,
      (next output).has_effect_evidence on_success (observed ++ on_success endpoint)

end FormalSpec
