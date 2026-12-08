import Lean

namespace Anechoic.ManifestChecks

open Lean

structure BlockOrigin where
  manifest : System.FilePath
  module_name : Name
  first_line : Nat
  last_line : Nat
  is_validation : Bool

private def import_policy : List (System.FilePath × List Name) := [
  ("anechoic_model_base.lean", [`Lean]),
  ("relation_catalog.lean", [`anechoic_model_base]),
  ("model_manifests.lean", [`anechoic_model_base, `relation_catalog]),
  ("manifest_source_checks.lean", [`Lean]),
  ("model_tree.lean", [`model_manifests]),
  ("entity_validation.lean", [`model_manifests]),
  ("entity_validation_checks.lean", [`model_ownership_checks]),
  ("generated_validation_checks.lean", [`model_ownership_checks]),
  ("model_ownership_checks.lean", [`model_tree, `entity_validation, `manifest_source_checks])
]

private def check_imports : IO Unit := do
  for (file, allowed) in import_policy do
    let source ← IO.FS.readFile file
    let (imports, _, messages) ← Elab.parseImports source (some file.toString)
    if messages.hasErrors then
      throw (IO.userError s!"{file}: invalid Lean import header")
    let init_imports : Array Import := #[{ module := `Init }, { module := `Init, isMeta := true }]
    let expected := init_imports ++ (allowed.map fun name => ({ module := name } : Import)).toArray
    unless imports == expected do
      let actual := String.intercalate ", " (imports.toList.drop 2 |>.map toString)
      throw (IO.userError s!"{file}: import policy requires {allowed}, found {actual}")

private def check_meaning (file : System.FilePath) (text : String) : IO Unit := do
  let [_, remainder] := text.splitOn "\n## Meaning\n\n"
    | throw (IO.userError s!"{file}: expected one Meaning section")
  let meaning := (remainder.splitOn "\n\n").headD ""
  let lines := meaning.splitOn "\n"
  unless lines.length == 2 || lines.length == 3 do
    throw (IO.userError s!"{file}: Meaning must be two or three lines")

private def locate_block (file : System.FilePath) (block : String) (is_validation : Bool)
    (modules : List (Name × String)) : IO BlockOrigin := do
  let mut locations := []
  for (module_name, source) in modules do
    match source.splitOn block with
    | [_] => pure ()
    | [before, after] =>
      if (before.isEmpty || before.endsWith "\n") && (after.isEmpty || after.startsWith "\n") then
        let first_line := (before.splitOn "\n").length
        let last_line := first_line + (block.splitOn "\n").length - 1
        locations := { manifest := file, module_name, first_line, last_line, is_validation } :: locations
    | _ => throw (IO.userError s!"{file}: its Lean block appears more than once in {module_name}.lean")
  let [origin] := locations
    | throw (IO.userError s!"{file}: expected its Lean block in exactly one compiled module")
  return origin

def manifest_origins : IO (Array BlockOrigin) := do
  let modules ← [`anechoic_model_base, `model_manifests, `relation_catalog, `model_ownership_checks].mapM fun name => do
    let source ← IO.FS.readFile s!"{name}.lean"
    return (name, source)
  let mut origins := #[]
  for directory in [("." : System.FilePath), "relations"] do
    let files ← directory.readDir
    for file in files.qsort (fun a b => a.path.toString < b.path.toString) do
      if file.path.extension == some "md" then
        let text ← IO.FS.readFile file.path
        let sections := (text.splitOn "```lean\n").drop 1
        let name := file.fileName
        let is_manifest := directory == "relations" || name.endsWith "-manifest.md" ||
          name.endsWith "-manifests.md" || name == "component-architecture-binding.md"
        if is_manifest then
          let headings := (text.splitOn "\n").filter (·.startsWith "## ")
          let required := ["## Meaning", "## Formal Manifest", "## Formal Validation"]
          unless headings == required do
            throw (IO.userError s!"{file.path}: expected Meaning, Formal Manifest, then Formal Validation")
          let before_manifest := (text.splitOn "\n## Formal Manifest\n").headD ""
          unless (before_manifest.splitOn "```lean\n").length == 1 do
            throw (IO.userError s!"{file.path}: Lean blocks must follow the Formal Manifest heading")
          if sections.isEmpty then
            throw (IO.userError s!"{file.path}: expected a Lean block")
          let fence_endings := (text.splitOn "\n").filter (· == "```")
          unless sections.length == fence_endings.length do
            throw (IO.userError s!"{file.path}: unmatched Lean block fence")
        unless sections.isEmpty do
          check_meaning file.path text
        for (content, section_index) in (text.splitOn "\n## Formal Validation\n").zipIdx do
          let blocks := (content.splitOn "```lean\n").drop 1
          if is_manifest && blocks.isEmpty then
            throw (IO.userError s!"{file.path}: empty formal section")
          for section_text in blocks do
            let block :: _ :: _ := section_text.splitOn "\n```"
              | throw (IO.userError s!"{file.path}: unterminated Lean block")
            let origin ← locate_block file.path block (section_index != 0) modules
            if let some prior := origins.find? (fun current =>
                current.module_name == origin.module_name &&
                decide (current.first_line ≤ origin.last_line && origin.first_line ≤ current.last_line)) then
              throw (IO.userError s!"{file.path}: its Lean block shares compiled source with {prior.manifest}")
            origins := origins.push origin
  return origins

run_cmd do
  check_imports
  let origins ← manifest_origins
  let manifests := origins.foldl (fun paths origin =>
    if paths.contains origin.manifest then paths else paths.push origin.manifest) (#[] : Array System.FilePath)
  logInfo m!"PASS imports and {origins.size} Lean blocks across {manifests.size} Manifests"

end Anechoic.ManifestChecks
