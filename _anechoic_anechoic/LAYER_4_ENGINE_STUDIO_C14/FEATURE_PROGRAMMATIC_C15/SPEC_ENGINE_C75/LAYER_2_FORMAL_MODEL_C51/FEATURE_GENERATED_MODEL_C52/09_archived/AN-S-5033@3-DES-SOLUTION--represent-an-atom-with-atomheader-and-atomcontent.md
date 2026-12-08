---
atom_family: SPEC
atom_id: AN-S-5033
container:
  component: C52
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  ANSWERS:
  - AN-S-3066@12
state:
  status: archived
  version: 3
  updated_at: '2026-12-01T02:58:33.305300+00:00'
---
## Summary

Represent an Atom with AtomHeader and AtomContent.

## Claim

### Prose Claim

AtomHeader and AtomContent are the bundled field types. Plan uses Atom's
field definitions unchanged. The shape profile omits Atom's own base and
dataclass field metadata.

### Formal Claim

```python shape
class Atom:
    header: AtomHeader
    content: AtomContent


class Plan(Atom):
    pass
```