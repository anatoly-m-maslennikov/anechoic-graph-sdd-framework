---
atom_family: SPEC
atom_id: AN-S-4821
concern:
  subject: Markdown with YAML Front Matter
  path: Model/Carrier/File//Non-executable File//Markdown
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
  updated_at: "2026-11-26T17:13:49.176708+00:00"
---

## Summary

Declare Markdown with YAML Front Matter

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Markdown

class MarkdownWithYAMLFrontMatter(Markdown):
    pass
```
