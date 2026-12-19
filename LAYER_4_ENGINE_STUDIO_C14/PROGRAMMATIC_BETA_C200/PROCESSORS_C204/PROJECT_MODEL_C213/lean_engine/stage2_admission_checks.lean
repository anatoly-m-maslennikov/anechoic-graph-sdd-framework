import stage2_manifest_admission

open Anechoic.Model (InlineSql declared_schema_template declared_package_template table_ddl_template
  view_ddl_template materialized_view_ddl_template BoundEndpoint ComponentInterfaces)
open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Declaration admission case failed: {name}")

private def check_rule_templates : IO Unit := do
  let method := "## Summary\nModule form\n\n## Purpose\nCheck source.\n\n## Formal Standard\n\n```lean\ndef limit := 25\n```\n"
  let claim := "## Summary\nFailure delivery\n\n## Claim\nCheck outcomes.\n"
  let formal := claim ++ "\n## Formal Claim\n\n```lean\ndef sends_error := true\n```\n"
  let prose := claim ++ "\n## Details\nPreserve the reported outcome.\n"
  let behavior := formal
  require "project Specifications admit a Method Standard"
    ((build_diagnostics .spec .project "method_standard" (some "SWE") true method).isEmpty)
  require "Policy and Behavior Trait admit each Claim form"
    (["policy", "behavior_trait"].all fun rule =>
      [formal, prose].all fun body =>
        (build_diagnostics .spec .project rule (some "SWE") true body).isEmpty)
  require "Policy and Behavior Trait reject mixed, missing, or malformed bodies"
    (["policy", "behavior_trait"].all fun rule =>
      [formal ++ "\n## Details\nProse.\n", claim,
       claim ++ "\n## Details\n\n```lean\n#guard true\n```\n",
       claim ++ "\n## Formal Claim\n\n```lean\n\n```\n"].all fun body =>
        !(build_diagnostics .spec .project rule (some "SWE") true body).isEmpty)
  require "Existing Policy carriers retain their historical body layout"
    ((build_diagnostics .spec .project "policy" (some "SWE") true
      "## Summary\nPrior rule\n\n## Policy\nExisting rule.\n\n## Details\nContext.\n").isEmpty)
  require "Method Standard rejects the rule Claim layout"
    ((build_diagnostics .spec .project "method_standard" (some "SWE") true behavior).contains
      ⟨"Formal Claim", .warning, "Undeclared section"⟩)
  require "Behavior Trait rejects a Formal Standard section"
    ((build_diagnostics .spec .project "behavior_trait" (some "SWE") true method).contains
      ⟨"Formal Standard", .warning, "Undeclared section"⟩)
  require "Retired Behavior Policy selector is refused"
    ((build_diagnostics .spec .project "behavior_policy" (some "SWE") true behavior).contains
      ⟨"Template", .warning, "Template is not admitted in this scope"⟩)
  require "Model branch refuses a project Method Standard"
    ((build_diagnostics .spec .model "method_standard" (some "ONT/CONT") true method).contains
      ⟨"Template", .warning, "Template is not admitted in this scope"⟩)

private def check_endpoint_languages : IO Unit := do
  let title := "## Summary\nCreate a table\n\n## Purpose\nInstall the table.\n"
  let formal_block := fun heading language text => s!"\n## {heading}\n\n~~~{language}\n{text}\n~~~\n"
  let sql := formal_block "Formal DDL" "sql" "CREATE TABLE stg.atoms (\n  atom_id VARCHAR\n);"
  let access := formal_block "Formal Access" "lean" "def access := ()"
  let legacy_endpoint := title ++ formal_block "Formal Identity" "lean" "def endpoint_id := \"EP1\"" ++
    formal_block "Formal Contract" "lean" "def input := Unit" ++
    formal_block "Formal Solution" "lean" "def sql : InlineSql := ⟨\"SELECT 1\", by decide⟩"
  let endpoint := legacy_endpoint.replace "\n## Formal Contract" (access ++ "\n## Formal Contract")
  let diagnostics := fun template body => build_diagnostics .spec .project template (some "SWE") true body
  require "Schema is a Declared Package template"
    (declared_schema_template.parent == declared_package_template.ref)
  require "DDL Templates share a direct parent"
    ([table_ddl_template, view_ddl_template, materialized_view_ddl_template].all
      (fun template => template.parent.name == declared_schema_template.ref.name))
  require "Endpoint accepts Lean with inline SQL" ((diagnostics "declared_package" endpoint).isEmpty)
  require "Declared Package requires Formal Access"
    ((diagnostics "declared_package" legacy_endpoint).contains ⟨"Formal Access", .warning, "Missing section"⟩)
  require "Existing Declared Package carrier retains its combined section"
    ((diagnostics "declared_package_manifest" legacy_endpoint).isEmpty)
  require "Identity must have the Formal prefix"
    ((diagnostics "declared_package" (endpoint.replace "## Formal Identity" "## Identity")).contains
      ⟨"Formal Identity", .warning, "Missing section"⟩)
  require "Import Declaration accepts the declared package sections"
    ((diagnostics "import_declaration" endpoint).isEmpty)
  let schema_identity := formal_block "Formal Identity" "lean" "def schemaIdentity := (\"C217\", \"projection\")"
  let json := formal_block "Formal Schema" "json" "{\"type\":\"object\"}"
  for token in ["table_ddl", "view_ddl", "materialized_view_ddl"] do
    require s!"{token} accepts a multiline SQL block" ((diagnostics token (title ++ schema_identity ++ sql)).isEmpty)
  require "Schema accepts a JSON Schema block" ((diagnostics "declared_schema" (title ++ schema_identity ++ json)).isEmpty)
  require "Schema rejects a SQL block"
    ((diagnostics "declared_schema" (title ++ schema_identity ++ json.replace "~~~json" "~~~sql")).contains
      ⟨"Formal Schema", .warning, "Expected exactly one fenced JSON block"⟩)
  require "The former Endpoint carrier token is retired"
    (!(diagnostics "endpoint_declaration" endpoint).isEmpty)
  require "Endpoint refuses an SQL formal block"
    ((diagnostics "declared_package" (endpoint.replace "~~~lean" "~~~sql")).contains
      ⟨"Formal Solution", .warning, "Expected exactly one fenced Lean block"⟩)
  require "Table DDL refuses a Lean formal block"
    ((diagnostics "table_ddl" (title ++ schema_identity ++ sql.replace "~~~sql" "~~~lean")).contains
      ⟨"Formal DDL", .warning, "Expected exactly one fenced SQL block"⟩)
  require "Declared Schema refuses an Endpoint Access section"
    ((diagnostics "declared_schema" (title ++ schema_identity ++ json ++ access)).contains
      ⟨"Formal Access", .warning, "Undeclared section"⟩)
  require "Endpoint refuses a separate SQL block in Purpose"
    ((diagnostics "declared_package" (endpoint.replace "Install the table." "Install the table.\n~~~sql\nSELECT 1\n~~~")).contains
      ⟨"Purpose", .warning, "Expected Lean in every code fence"⟩)

example :
    let read : BoundEndpoint := ⟨"read", "REST", String, Nat⟩
    let write : BoundEndpoint := ⟨"write", "IPC", Nat, Unit⟩
    let component : ComponentInterfaces :=
      ⟨[read, write], [⟨"read", .endpoint read⟩,
        ⟨"rows", .schema (.ddl "rows" "CREATE TABLE rows (id INT)")⟩,
        ⟨"input", .schema (.json_schema "input" "{}")⟩]⟩
    component.endpoints.map (·.name) = ["read", "write"] ∧
      (component.packages.filter fun package =>
        match package.declaration with | .schema _ => true | .endpoint _ => false).length = 2 := by decide

example : InlineSql := ⟨"SELECT 1", by decide⟩
example : ¬ ∃ sql : InlineSql, sql.text = "SELECT\n1" := by
  intro found
  rcases found with ⟨sql, same⟩
  have impossible := sql.single_line.1
  rw [same] at impossible
  exact (by decide : ¬ ("SELECT\n1" : String).toList.contains '\n' = false) impossible

example : ¬ ∃ sql : InlineSql, sql.text = "SELECT\r1" := by
  intro found
  rcases found with ⟨sql, same⟩
  have impossible := sql.single_line.2
  rw [same] at impossible
  exact (by decide : ¬ ("SELECT\r1" : String).toList.contains '\r' = false) impossible

#eval show IO Unit from do
  check_rule_templates
  check_endpoint_languages
  IO.println "PASS Stage 2 Declaration admission and rule Template controls"
