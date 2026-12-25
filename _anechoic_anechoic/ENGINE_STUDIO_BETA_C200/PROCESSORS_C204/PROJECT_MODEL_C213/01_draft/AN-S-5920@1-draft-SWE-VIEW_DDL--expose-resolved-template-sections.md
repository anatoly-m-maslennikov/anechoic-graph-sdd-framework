---
atom_family: SPEC
atom_id: AN-S-5920
container:
  component: C213
tier: 2
context:
  template: view_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T11:41:51Z'
---

## Summary

Expose resolved Template sections

## Purpose

Expose ordered required sections for each checked Template layout on the
current Model basis. Layout zero is the default; alternatives are numbered in
authored order starting at one. Section positions start at one within each
layout. Keep layouts distinct. The nullable section language is an explicit
per-section override, not an inference that an unmarked section is formal.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C213", "canon.v_resolved_template_sections"⟩
```

## Formal DDL

```sql
CREATE VIEW IF NOT EXISTS canon.v_resolved_template_sections AS
WITH layouts AS (
    SELECT template.id, template.basis, template.template, 0 AS layout,
           json_extract(template.template, '$.sections') AS sections
    FROM canon.mrt_resolved_templates AS template
    JOIN canon.mrt_model AS model ON model.basis = template.basis
    UNION ALL
    SELECT template.id, template.basis, template.template,
           CAST(alternative.key AS INTEGER) + 1, alternative.value
    FROM canon.mrt_resolved_templates AS template
    JOIN canon.mrt_model AS model ON model.basis = template.basis
    CROSS JOIN LATERAL json_each(template.template, '$.section_alternatives') AS alternative
), ordered_sections AS (
    SELECT layouts.id, layouts.basis, layouts.template, layouts.layout,
           CAST(section.key AS INTEGER) + 1 AS position,
           json_extract_string(section.value, '$') AS section_name
    FROM layouts CROSS JOIN LATERAL json_each(layouts.sections) AS section
)
SELECT id AS template_id, basis AS model_basis, layout, position, section_name,
       (SELECT json_extract_string(language.value, '$')
        FROM json_each(ordered_sections.template, '$.formal_section_languages') AS language
        WHERE language.key = ordered_sections.section_name) AS formal_language_override
FROM ordered_sections;
```
