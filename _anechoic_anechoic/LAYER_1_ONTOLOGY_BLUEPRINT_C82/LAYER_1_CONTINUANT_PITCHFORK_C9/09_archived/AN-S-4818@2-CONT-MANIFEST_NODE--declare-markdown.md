---
atom_family: SPEC
atom_id: AN-S-4818
concern:
  subject: Markdown
  path: Model/Carrier/File//Non-executable File
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T17:13:49.161522+00:00"
---

## Summary

Declare Markdown

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import NonExecutableFile

class Markdown(NonExecutableFile):
    pass
```
