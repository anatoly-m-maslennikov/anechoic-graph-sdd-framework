import ParsedAtomRows
import PublishedAtomSchema
import stage2_model
import LocalDatabase

namespace Anechoic.AtomPublication

open Lean (Json toJson)
open Anechoic.LocalDatabase (SqlStatement)
open Anechoic.Model

structure ProjectionTemplate where
  selectors : List String
  headings : List String
  canonical : List (String × String) := []

def ProjectionTemplate.column_headings (template : ProjectionTemplate) : List String :=
  template.headings.map fun heading =>
    ((template.canonical.find? (·.1 == heading)).map Prod.snd).getD heading

def ProjectionTemplate.from_resolved (template : Stage2.Template) : ProjectionTemplate :=
  let bindings := match template.id.toLower with
    | "component_declaration" | "project_declaration" | "component_manifest" | "project_manifest" =>
      [("Component Identity", "Formal Identity"), ("Component Contract", "Formal Contract")]
    | "declared_package" | "import_declaration" | "declared_package_manifest" | "import_manifest" =>
      [("Identity", "Formal Identity"), ("Contract", "Formal Contract"), ("Solution", "Formal Solution")]
    | _ => []
  let sections := template.all_sections
  let bindings := bindings ++
    (if sections.contains "Formal Declaration" then [("Formal Manifest", "Formal Declaration")] else [])
  let headings := sections ++ (bindings.filter (sections.contains ∘ Prod.snd)).map Prod.fst
  ⟨template.id :: template.aliases, headings, bindings⟩

/-- The resolved Templates supply the accepted layout and the canonical heading bindings. -/
def normalize_sections (templates : List ProjectionTemplate) (header content : Json) : Except String Json := do
  let selector := (header_value header Atom.Header.Directive.template.ref.path).bind Json.getStr?
  let selected := templates.filter fun template =>
    selector.toOption.any fun token => template.selectors.any (·.toLower == token.toLower)
  let mapping ← match selected with
    | [] => .ok []
    | [template] =>
      .ok (template.canonical.filter (template.headings.contains ∘ Prod.fst))
    | _ => .error "More than one resolved Template matches the Atom"
  let fields ← content.getObj?
  let normalized := fields.toList.map fun (heading, text) =>
    (((mapping.find? (·.1 == heading)).map Prod.snd).getD heading, text)
  let keys := normalized.map Prod.fst
  if keys.eraseDups.length != keys.length then throw "Two Atom sections resolve to the same canonical heading"
  return Json.mkObj normalized

private def formal_hash_headings : List (String × List String) := [("identity", ["Formal Identity"]), ("access", ["Formal Access"]), ("boundaries", ["Formal Boundaries"]),
    ("contract", ["Formal Contract"]), ("solution", ["Formal Solution"]), ("formal_endpoints", ["Formal Endpoints"]),
    ("formal_claim", ["Formal Declaration", "Formal Manifest"])]
def sections_for_hashes (content : Json) : Json :=
  Json.mkObj (formal_hash_headings.filterMap fun (key, headings) =>
    (headings.findSome? (fun heading => (content.getObjVal? heading).toOption)).map (key, ·))

/-- Keep the same first-alias and case-insensitive selector rules as the Lean reference. -/
def stage_template_bindings (templates : List ProjectionTemplate) : SqlStatement :=
  let rows := templates.zipIdx.flatMap fun (template, index) =>
    let aliases := template.canonical.filter (template.headings.contains ∘ Prod.fst)
    let names := (aliases.map Prod.fst).eraseDups
    let mapping := Json.mkObj (names.filterMap fun name =>
      (aliases.find? (·.1 == name)).map fun entry => (name, toJson entry.2))
    template.selectors.map String.toLower |>.eraseDups |>.map fun selector =>
      Json.mkObj [("selector", toJson selector), ("template_id", toJson index), ("aliases", mapping)]
  let selector_path := "/" ++ String.intercalate "/"
    (Atom.Header.Directive.template.ref.path.drop 1 |>.map fun part =>
      (part.replace "~" "~0").replace "/" "~1")
  let hashes := formal_hash_headings.flatMap fun (key, headings) =>
    headings.zipIdx.map fun (heading, priority) =>
      Json.mkObj [("key", toJson key), ("heading", toJson heading), ("priority", toJson priority)]
  ⟨"CREATE TEMP TABLE c217_template_bindings AS SELECT ?::JSON AS rules, ?::VARCHAR AS selector_path, ?::JSON AS hash_headings;",
    [toJson (toJson rows).compress, toJson selector_path, toJson (toJson hashes).compress]⟩

/-- Connection-local projection input. Invalid content remains a candidate with a source-local issue. -/
def normalized_staged_atoms : SqlStatement :=
  ⟨r#"CREATE TEMP VIEW c217_normalized_atoms AS
WITH rule_set AS (
    SELECT unnest(rule) FROM (
        SELECT unnest(json_transform_strict(rules,
            '[{"selector":"VARCHAR","template_id":"UBIGINT","aliases":"JSON"}]')) AS rule
        FROM temp.main.c217_template_bindings
    )
), matched AS (
    SELECT s.*, json_type(s.content) = 'OBJECT' AS is_object,
           coalesce(selected.template_count, 0) AS template_count, selected.aliases
    FROM temp.main.c217_staged_atoms AS s
    CROSS JOIN temp.main.c217_template_bindings AS settings
    LEFT JOIN LATERAL (
        SELECT count(*) AS template_count, first(rule_set.aliases ORDER BY rule_set.template_id) AS aliases
        FROM rule_set
        WHERE json_type(json_extract(s.header, settings.selector_path)) = 'VARCHAR'
          AND rule_set.selector = translate(json_extract_string(s.header, settings.selector_path),
                'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')
    ) AS selected ON true
), section_rows AS (
    SELECT m.filepath,
           coalesce(json_extract_string(m.aliases, '/' || replace(replace(section.key, '~', '~0'), '/', '~1')),
                    section.key) AS heading,
           section.value
    FROM matched AS m
    CROSS JOIN LATERAL json_each(CASE WHEN m.is_object THEN m.content ELSE '{}'::JSON END) AS section
), per_path AS (
    SELECT filepath, count(*) <> count(DISTINCT heading) AS collision,
           json_group_object(heading, value) AS normalized_content
    FROM section_rows GROUP BY filepath
), hash_headings AS (
    SELECT unnest(heading) FROM (
        SELECT unnest(json_transform_strict(hash_headings,
            '[{"key":"VARCHAR","heading":"VARCHAR","priority":"UBIGINT"}]')) AS heading
        FROM temp.main.c217_template_bindings
    )
), first_sections AS (
    SELECT s.filepath, h.key, first(s.value ORDER BY h.priority) AS value
    FROM section_rows AS s JOIN hash_headings AS h USING (heading)
    GROUP BY s.filepath, h.key
), formal_sections AS (
    SELECT filepath, json_group_object(key, value) AS sections
    FROM first_sections GROUP BY filepath
)
SELECT m.filename, m.filepath, m.header,
       CASE WHEN m.template_count > 1 OR NOT coalesce(m.is_object, false) OR coalesce(p.collision, false)
            THEN NULL ELSE coalesce(p.normalized_content, '{}'::JSON) END AS content,
       CASE WHEN m.template_count > 1 OR NOT coalesce(m.is_object, false) OR coalesce(p.collision, false)
            THEN NULL ELSE coalesce(f.sections, '{}'::JSON) END AS formal_sections,
       CASE WHEN m.template_count > 1 THEN 'ambiguous_template'
            WHEN NOT coalesce(m.is_object, false) THEN 'invalid_content'
            WHEN p.collision THEN 'duplicate_canonical_heading' END AS section_error
FROM matched AS m LEFT JOIN per_path AS p USING (filepath)
LEFT JOIN formal_sections AS f USING (filepath);"#, []⟩

end Anechoic.AtomPublication
