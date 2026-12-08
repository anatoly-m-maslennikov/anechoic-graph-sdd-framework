---
atom_family: SPEC
atom_id: AN-S-3063
container:
  component: C24
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 4
  updated_at: "2026-11-24T23:12:55.813309+00:00"
---

## Summary

Declare SUBJECT_ATOM_GATHERER_PROMPT

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C57',
        name='SUBJECT_ATOM_GATHERER_PROMPT',
        viewpoint_whitelist=['DES'],
        boundaries={'code': {'exports': {}, 'imports': {'only': []}},
                    'state': {'reads': [], 'writes': []},
                    'io': {'server': {'guide_subject_atom_gathering': {'outcomes': {
                        'read_only_handoff': {
                            'must_effect': [('guidance.current_sources', 'pinning_required'),
                                            ('guidance.parent_context', 'pinning_required'),
                                            ('guidance.dependency_context', 'pinning_required'),
                                            ('guidance.gaps', 'reporting_required')],
                            'forbid_effect': ['draft_write', 'atom_rewrite'],
                        },
                    }}}}},
    ),
)
```

## Boundary scope

This definition covers subject_atom_gatherer.prompt.md, an unseparated asset in FEATURE_SUBJECT_TREE_ATOM_REWRITE_PROMPT. The carrier instructs a consumer; it does not perform the described reads or state effects.
