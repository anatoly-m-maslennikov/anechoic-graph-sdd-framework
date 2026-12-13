import FormalSpecBackend

namespace FormalSpec

-- Errors terminate in Graph.run. Every successful observation has a continuation.
def Graph.has_terminal_on_every_branch : Graph Endpoint Effect → Prop
  | .finish _ => True
  | .call _ next => ∀ output, (next output).has_terminal_on_every_branch

theorem Graph.all_branches_have_a_terminal (graph : Graph Endpoint Effect) :
    graph.has_terminal_on_every_branch := by
  induction graph with
  | finish _ => trivial
  | call _ _ checked => exact checked

end FormalSpec
