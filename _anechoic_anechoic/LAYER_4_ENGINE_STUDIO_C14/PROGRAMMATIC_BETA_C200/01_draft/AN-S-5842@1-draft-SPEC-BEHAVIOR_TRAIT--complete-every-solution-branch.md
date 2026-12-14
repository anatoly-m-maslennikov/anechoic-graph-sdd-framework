---
atom_family: SPEC
atom_id: AN-S-5842
container:
  component: C200
tier: 2
context:
  template: behavior_trait
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:07.639466+00:00'
---

## Summary

Complete every Solution branch

## Purpose

Each reachable branch of a declared Solution either invokes a permitted
Endpoint with a typed continuation or reaches a terminal outcome. A reported
error ends that invocation. This proves the declared graph, with
implementation coverage checked separately.

## Formal Trait

```lean
import FormalSpecBackend

namespace FormalSpec

-- Each declared continuation reaches a terminal node.
def Graph.has_terminal_on_every_branch : Graph Endpoint Effect → Prop
  | .finish _ => True
  | .call _ next => ∀ output, (next output).has_terminal_on_every_branch

theorem Graph.all_branches_have_a_terminal (graph : Graph Endpoint Effect) :
    graph.has_terminal_on_every_branch := by
  induction graph with
  | finish _ => trivial
  | call _ _ checked => exact checked

end FormalSpec
```
