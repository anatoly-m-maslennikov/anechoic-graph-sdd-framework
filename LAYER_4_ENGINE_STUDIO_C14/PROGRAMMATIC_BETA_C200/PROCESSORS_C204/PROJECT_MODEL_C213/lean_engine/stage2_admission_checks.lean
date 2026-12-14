import stage2_manifest_admission

open Anechoic.Model (InlineSql endpoint_manifest_template table_ddl_template)
open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Manifest admission case failed: {name}")

private def source (number : Nat) : ManifestSource :=
  ⟨s!"model/{number}.md", some s!"AN-C-{number}@1"⟩

private def check_chain (length : Nat) : IO Unit := do
  let admitted := CheckedManifest.mk (source (length + 1)) [] []
  let broken := CheckedManifest.mk (source 0) []
    [⟨"Formal Manifest", .error, "Lean compilation failed"⟩]
  let dependents := (List.range length).map fun index =>
    CheckedManifest.mk (source (index + 1)) [source index] []
  let roster := broken :: admitted :: dependents
  let result ← IO.ofExcept (admit_checked_manifests roster.reverse)
  require "independent Manifest retained" (result.retained == [admitted.source])
  let expected := (List.range length).reverse.map fun index =>
    ManifestWarning.mk (source (index + 1)) (.unavailable_dependency (source index))
  let warning := ManifestWarning.mk broken.source
    (.diagnostic ⟨"Formal Manifest", .warning, "Lean compilation failed"⟩)
  require "each dependent identifies its skipped prerequisite" (result.warnings == expected ++ [warning])
  let settled ← IO.ofExcept (admit_checked_manifests roster)
  require "discovery order leaves the same admission and warnings"
    (settled.retained == result.retained && settled.warnings == [warning] ++ expected.reverse)

private def check_source_diagnostics : IO Unit := do
  let body := "## Summary\nLegacy\n\n## Claim\nLegacy declaration\n"
  let legacy := CheckedManifest.mk (source 1) []
    (build_diagnostics .project_config .model "node_manifest" (some "ONT/CONTINUANT") true body)
  let bad_header := CheckedManifest.mk ⟨"model/bad-header.md", none⟩ []
    (build_diagnostics .project_config .model "node_manifest" (some "ONT/CONTINUANT") false body)
  let result ← IO.ofExcept (admit_checked_manifests [legacy, bad_header])
  require "unchanged legacy body is skipped" (result.retained.isEmpty &&
    result.warnings.contains ⟨legacy.source, .diagnostic ⟨"Claim", .warning, "Undeclared section"⟩⟩)
  require "unknown Atom reference retains the source path"
    (result.warnings.contains ⟨bad_header.source, .diagnostic ⟨"Header", .warning, "Invalid Header"⟩⟩)

private def check_exact_dependencies : IO Unit := do
  let pinned := source 1
  let replacement := CheckedManifest.mk { pinned with atom_ref := some "AN-C-1@2" } [] []
  let child := CheckedManifest.mk (source 2) [pinned] []
  let result ← IO.ofExcept (admit_checked_manifests [child, replacement])
  require "a different revision at the same path cannot satisfy a dependency"
    (result.retained == [replacement.source] &&
      result.warnings == [⟨child.source, .unavailable_dependency pinned⟩])
  let parent := CheckedManifest.mk pinned [] []
  let complete ← IO.ofExcept (admit_checked_manifests [child, parent])
  require "dependency order does not affect a valid roster"
    (complete.retained == [child.source, parent.source] && complete.warnings.isEmpty)
  require "refuse two inputs at the same path"
    (!(admit_checked_manifests [parent, replacement]).isOk)

private def check_rule_templates : IO Unit := do
  let method := "## Summary\nModule form\n\n## Purpose\nCheck source.\n\n## Formal Standard\n\n```lean\ndef limit := 25\n```\n"
  let behavior := "## Summary\nFailure delivery\n\n## Purpose\nCheck outcomes.\n\n## Formal Trait\n\n```lean\ndef sends_error := true\n```\n"
  require "project Specifications admit a Method Standard"
    ((build_diagnostics .spec .project "method_standard" (some "SWE") true method).isEmpty)
  require "project Specifications admit a Behavior Trait"
    ((build_diagnostics .spec .project "behavior_trait" (some "SWE") true behavior).isEmpty)
  require "Method Standard rejects a Formal Trait section"
    ((build_diagnostics .spec .project "method_standard" (some "SWE") true behavior).contains
      ⟨"Formal Trait", .warning, "Undeclared section"⟩)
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
  let endpoint := title ++ formal_block "Formal Identity" "lean" "def endpoint_id := \"EP1\"" ++
    formal_block "Formal Contract" "lean" "def input := Unit" ++
    formal_block "Formal Solution" "lean" "def sql : InlineSql := ⟨\"SELECT 1\", by decide⟩"
  let diagnostics := fun template body => build_diagnostics .spec .project template (some "SWE") true body
  require "Table DDL narrows the Endpoint Manifest"
    (table_ddl_template.parent == endpoint_manifest_template.ref)
  require "Endpoint accepts Lean with inline SQL" ((diagnostics "endpoint_manifest" endpoint).isEmpty)
  require "Table DDL accepts multiline SQL" ((diagnostics "table_ddl" (title ++ sql)).isEmpty)
  require "Endpoint refuses an SQL formal block"
    ((diagnostics "endpoint_manifest" (endpoint.replace "~~~lean" "~~~sql")).contains
      ⟨"Formal Solution", .warning, "Expected exactly one fenced Lean block"⟩)
  require "Table DDL refuses a Lean formal block"
    ((diagnostics "table_ddl" (title ++ sql.replace "~~~sql" "~~~lean")).contains
      ⟨"Formal DDL", .warning, "Expected exactly one fenced SQL block"⟩)
  require "Endpoint refuses a separate SQL block in Purpose"
    ((diagnostics "endpoint_manifest" (endpoint.replace "Install the table." "Install the table.\n~~~sql\nSELECT 1\n~~~")).contains
      ⟨"Purpose", .warning, "Expected Lean in every code fence"⟩)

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
  let sizes ← IO.getRandomBytes 12
  for byte in sizes do
    check_chain (2 + byte.toNat % 8)
  check_source_diagnostics
  check_exact_dependencies
  check_rule_templates
  check_endpoint_languages
  IO.println "PASS Stage 2 Manifest admission and rule Template controls"
