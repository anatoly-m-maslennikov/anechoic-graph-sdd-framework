import Lean

namespace Anechoic.Model.Stage2

open Lean

structure ManifestSource where
  path : String
  atom_ref : Option String
  deriving BEq, Hashable, Repr, ToJson, FromJson

structure ManifestDependencies where
  source : ManifestSource
  module_name : Name
  imports : List Name
  parent : Option ManifestSource := none
  deriving ToJson, FromJson

inductive ManifestAdmissionIssue where
  | rejected (diagnostic : String)
  | unavailable_dependency (dependency : ManifestSource)
  | duplicate_module (name : Name) (retained : ManifestSource)
  | dependency_cycle (waiting_on : List ManifestSource)
  deriving ToJson, FromJson

structure ManifestBuild α ε where
  state : α
  accepted : List ManifestDependencies
  skipped : List (ManifestDependencies × ManifestAdmissionIssue)
  stopped : Option ε

inductive ManifestStep α ε where
  | accepted (state : α)
  | rejected (diagnostic : String)
  | stopped (error : ε)

private def waiting_on (entry : ManifestDependencies)
    (pending accepted : List ManifestDependencies) : List ManifestSource :=
  pending.filterMap fun provider =>
    if entry.parent == some provider.source ||
        (entry.imports.contains provider.module_name &&
          !accepted.any (·.module_name == provider.module_name)) then
      some provider.source
    else none

private def unavailable_dependency (entry : ManifestDependencies)
    (roster accepted : List ManifestDependencies) : Option ManifestSource :=
  let missing_parent := entry.parent.filter fun parent => !accepted.any (·.source == parent)
  missing_parent.orElse fun _ => roster.findSome? fun provider =>
    if entry.imports.contains provider.module_name &&
        !accepted.any (·.module_name == provider.module_name) then
      some provider.source
    else none

def apply_manifests {α β ε : Type} (basis roster : List ManifestDependencies)
    (candidates : List (ManifestDependencies × β)) (initial : α)
    (apply : α → ManifestDependencies → β → IO (ManifestStep α ε)) :
    IO (ManifestBuild α ε) := do
  let mut state := initial
  let mut accepted := []
  let mut skipped := #[]
  let mut pending := candidates
  for _ in [:candidates.length] do
    if pending.isEmpty then break
    let known := accepted ++ basis
    let unfinished := pending.map Prod.fst
    let some (entry, payload) := pending.find? (fun (entry, _) =>
        known.any (·.module_name == entry.module_name) ||
          (waiting_on entry unfinished known).isEmpty) | do
      for (entry, _) in pending do
        skipped := skipped.push (entry, .dependency_cycle (waiting_on entry unfinished known))
      break
    pending := pending.filter (fun (other, _) => other.source != entry.source)
    if let some winner := known.find? (·.module_name == entry.module_name) then
      skipped := skipped.push (entry, .duplicate_module entry.module_name winner.source)
    else if let some dependency := unavailable_dependency entry roster known then
      skipped := skipped.push (entry, .unavailable_dependency dependency)
    else
      match ← apply state entry payload with
      | .accepted next =>
        state := next
        accepted := entry :: accepted
      | .rejected issue => skipped := skipped.push (entry, .rejected issue)
      | .stopped error => return ⟨state, accepted.reverse, skipped.toList, some error⟩
  return ⟨state, accepted.reverse, skipped.toList, none⟩

inductive ManifestCompilerOutcome where
  | compiled
  | manifest_rejected (diagnostic : String)
  | compiler_failure (phase diagnostic : String)
  deriving ToJson

private def decode_outcome (json : Json) (destination : System.FilePath) :
    IO ManifestCompilerOutcome := do
  let status ← IO.ofExcept (json.getObjValAs? String "status")
  match status with
  | "compiled" =>
    if ← destination.pathExists then
      let metadata ← destination.metadata
      if metadata.type == .file && metadata.byteSize > 0 then return .compiled
    return .compiler_failure "read_outcome" "Lean omitted the compiled module"
  | "manifest_rejected" =>
    let diagnostic ← IO.ofExcept (json.getObjValAs? String "diagnostic")
    if !diagnostic.trimAscii.isEmpty && !(← destination.pathExists) then
      return .manifest_rejected diagnostic.trimAsciiEnd.toString
    return .compiler_failure "read_outcome" "Lean returned an invalid Manifest rejection"
  | "compiler_failure" =>
    let phase ← IO.ofExcept (json.getObjValAs? String "phase")
    let diagnostic ← IO.ofExcept (json.getObjValAs? String "diagnostic")
    return .compiler_failure phase diagnostic.trimAsciiEnd.toString
  | _ => return .compiler_failure "read_outcome" s!"Unexpected Lean compiler status {status}"

def compile_manifest_module (run : Array String → IO IO.Process.Output)
    (runner : System.FilePath) (module_name : Name) (source destination receipt : System.FilePath) :
    IO ManifestCompilerOutcome := do
  try IO.FS.createDirAll (destination.parent.getD ".")
  catch error => return .compiler_failure "write_module" error.toString
  let result ← try run #["--run", runner.toString, module_name.toString, source.toString,
      destination.toString, receipt.toString]
    catch error => return .compiler_failure "run_compiler" error.toString
  if result.exitCode != 0 then
    let streams := [result.stdout, result.stderr].map (·.trimAscii.toString)
    let detail := String.intercalate "\n" (streams.filter (· != ""))
    return .compiler_failure "run_compiler" (s!"Lean exited {result.exitCode}\n{detail}".trimAsciiEnd.toString)
  try decode_outcome (← IO.ofExcept (Json.parse (← IO.FS.readFile receipt))) destination
  catch error => return .compiler_failure "read_outcome" error.toString

end Anechoic.Model.Stage2
