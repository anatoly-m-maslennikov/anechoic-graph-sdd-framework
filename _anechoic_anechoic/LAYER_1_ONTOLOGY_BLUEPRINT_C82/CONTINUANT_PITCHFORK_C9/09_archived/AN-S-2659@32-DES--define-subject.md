---
atom_family: SPEC
atom_id: AN-S-2659
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: "archived"
  version: 32
  updated_at: "2026-11-25T22:11:26.687504+00:00"
---
## Summary

Define Subject

## Claim

### Prose Claim


Things or topics an Atom governs or depends on.



An Atom.Header.Subjects target must name the thing or topic the Atom governs or depends on; it is not a copied target, intermediate Subject object, or a requirement for a separate entity kind.

## Details

- GOVERNS and DEPENDS_ON are separate connected relations. Each relation connects an Atom to a target in the Subject graph.
- a Subject names the target; it is not the relation, an intermediate Subject object, or a copied target. A target may be a classification axis or another topic without being a separate entity kind.
- the set of Subjects forms a graph, and a full canonical Subject path names a target in that graph.
- Entity is the canonical expression root. Its direct branches follow the governing Entity Definition in CA-R-2462; this Rule does not enumerate a closed branch set. Object specializes into Continuant and Occurrent. A source path retains the declared operators and full qualification; a short display label is not another identity or alias.
- An Atom's Local Scope Unit does not determine its Subject. Name the governed thing or topic rather than copying that Scope Unit.
