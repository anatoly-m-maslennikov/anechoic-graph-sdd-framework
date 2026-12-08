import SchemaChecks
import FileRouting

namespace Anechoic.Programmatic.Endpoint

def fileScope : Scope := ⟨"project-a", "run-a", "i-a"⟩
def fileRequest : AccessRequest :=
  ⟨⟨"project-a", "run-a", "i-a", .atomLifecycle, "root-scope", "move_atom"⟩, .fileAdapter, .fileMove⟩
def fileGrant : Grant := ⟨fileRequest.scope, .fileAdapter, .fileMove, .rw⟩
def fileHandle : FileHandle := ⟨"h1", "project-a", "run-a", "i-a", .atomLifecycle, "repo", .rw⟩
def fileEndpointGrant : EndpointGrant := ⟨fileScope, .component .atomLifecycle, .fileAdapter, "apply_file_effects"⟩

example : admitsFileEdit fileEndpointGrant fileScope fileHandle "h1" fileGrant fileRequest
    moveExample moveExample.before = true := by decide

example : admitsFileEdit fileEndpointGrant fileScope { fileHandle with mode := .ro } "h1" fileGrant
    fileRequest moveExample moveExample.before = false := by decide

def foreignMove : FileMutation :=
  .move ⟨"repo", "old", "root-scope"⟩ ⟨"foreign-root", "new", "root-scope"⟩ "bytes-a"

example : admitsFileEdit fileEndpointGrant fileScope fileHandle "h1" fileGrant fileRequest
    foreignMove foreignMove.before = false := by decide

example : conforms 32 editReceipt (.object [("effects", .array []), ("read_back", .boolean true)]) =
    false := by decide

example :
    let emptyDigestPlan : FileMutation := .move ⟨"repo", "old", "root-scope"⟩ ⟨"repo", "new", "root-scope"⟩ ""
    admitsFileEdit fileEndpointGrant fileScope fileHandle "h1" fileGrant fileRequest
      emptyDigestPlan emptyDigestPlan.before = false ∧
    confirmsMutation emptyDigestPlan ⟨some emptyDigestPlan.after, .verified emptyDigestPlan.after⟩ = false := by decide

example :
    let edit : FileMutation := .edit ⟨"repo", "old", "root-scope"⟩ "old-bytes" "new-bytes"
    let traversal : FileMutation := .move ⟨"repo", "old", "root-scope"⟩
      ⟨"repo", "nested/../new", "root-scope"⟩ "bytes-a"
    let samePath : FileMutation := .move ⟨"repo", "old", "root-scope"⟩
      ⟨"repo", "old", "root-scope"⟩ "bytes-a"
    ([edit, traversal, samePath].all fun plan =>
      !admitsFileEdit fileEndpointGrant fileScope fileHandle "h1" fileGrant fileRequest plan plan.before) =
      true := by decide

example :
    let blankOperation := { fileRequest with scope := { fileRequest.scope with operation := "" } }
    let blankGrant := { fileGrant with scope := blankOperation.scope }
    admitsFileEdit fileEndpointGrant fileScope fileHandle "other-handle" fileGrant fileRequest
      moveExample moveExample.before = false ∧
    admitsFileEdit fileEndpointGrant fileScope fileHandle "h1" blankGrant blankOperation
      moveExample moveExample.before = false ∧
    admitsFileEdit fileEndpointGrant fileScope fileHandle "h1" fileGrant fileRequest
      moveExample moveExample.after = false := by decide

example :
    let input fields := Value.object [
      ("handle", .text "h1"), ("expected", .array [
        .object [("path", .text "old"), ("sha256", .text "bytes-a")],
        .object [("path", .text "new"), ("sha256", .nullValue)]]),
      ("payloads", .object []), ("effects", .array [.object (("path", .text "new") :: fields)])]
    let submitted operation digest previous :=
      acceptsRequest apply_file_effects (input ([("operation", .text operation), ("sha256", digest)] ++ previous))
    let previous := [("previous_path", Value.text "old")]
    submitted "move" (.text "bytes-a") previous = true ∧
    submitted "move" (.text "bytes-a") [] = false ∧
    submitted "create" .nullValue [] = false ∧
    submitted "edit" (.text "bytes-a") previous = false := by decide

example :
    let check mode action :=
      let request := { fileRequest with action := action }
      let grant := { fileGrant with action := action }
      admitsPath { fileHandle with mode := mode } "h1" grant request ⟨"repo", "old", "root-scope"⟩
    check .ro .fileFind = true ∧ check .ro .fileRead = true ∧
    check .ro .fileEdit = false ∧ check .rw .fileRead = true := by decide

example :
    let receipt := FileEditReceipt.mk (some moveExample.after) (.verified moveExample.after)
    let remaining : FileMutation := .create ⟨"repo", "later", "root-scope"⟩ "bytes-b"
    (observedCase apply_file_effects .partiallySucceeded).any
      (fun branch => branch.faults.contains .outcomeUnknown && branch.effects == [.file]) = true ∧
    (observedCase apply_file_effects .unknown).any (fun branch => branch.effects.isEmpty) = true ∧
    confirmsCompletedPrefix [moveExample, remaining] [receipt] = true := by decide

end Anechoic.Programmatic.Endpoint
