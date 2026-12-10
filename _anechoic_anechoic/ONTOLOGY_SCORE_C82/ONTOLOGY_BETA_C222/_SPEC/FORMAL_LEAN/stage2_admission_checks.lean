import stage2_manifest_admission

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

#eval show IO Unit from do
  let sizes ← IO.getRandomBytes 12
  for byte in sizes do
    check_chain (2 + byte.toNat % 8)
  check_source_diagnostics
  check_exact_dependencies
  IO.println "PASS 41 Stage 2 Manifest admission controls"
