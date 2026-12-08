---
atom_family: SPEC
atom_id: AN-S-2232
container:
  component: C9
tier: 3
context:
  viewpoint: DevOps
state:
  status: archived
  version: 2
  updated_at: 2026-11-02 00:18:22 +0400
---
## Summary

Encode Node Declarations in YAML

## Claim

Node Declaration carriers require role, form and subjects.active. Encode passive Subjects as subjects.passive when present. Omit the author field.

```CFEL
Atom.Role >> @Carrier//Markdown file.frontmatter.role;
Atom.Form >> @Carrier//Markdown file.frontmatter.form;
Atom.Subjects.Active >> @Carrier//Markdown file.frontmatter.subjects.active;
Atom.Subjects.Passive >> @Carrier//Markdown file.frontmatter.subjects.passive;
Atom.Relations >> @Carrier//Markdown file.frontmatter.relations
```

- Active and Passive Subjects are authored sets.
- Derive HAS_ACTIVE_SUBJECT from subjects.active. Do not store it twice.
- Store authored instance references under relations.
- The containment reference key is its target kind: atom or scope_unit. The referenced target must match that kind.
- contained_by encodes IS_CONTAINED_BY; CONTAINS is derived.
- Relation links do not duplicate Subject membership.

## Details

```yaml
role: Requirement
form: Declaration
subjects:
  active:
    - "<active Node path>"
  passive:
    - "<passive Node path>"
relations:
  contained_by:
    scope_unit: ENGINE
```
