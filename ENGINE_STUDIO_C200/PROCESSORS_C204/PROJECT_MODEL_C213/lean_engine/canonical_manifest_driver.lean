module

import all Lean.Shell
import Lean.Linter.PersistentLintLog

open Lean

public inductive CompilerPhase where
  | read_source | parse_header | load_imports | elaborate | write_module

public inductive CompileError where
  | manifest_rejected (diagnostic : String)
  | compiler_failure (phase : CompilerPhase) (diagnostic : String)

private def run_phase (phase : CompilerPhase) (action : IO α) : EIO CompileError α := do
  match ← action.toBaseIO with
  | .ok value => return value
  | .error error => throw (.compiler_failure phase error.toString)

private def diagnostics (messages : MessageLog) : BaseIO String := do
  let rendered ← messages.unreported.toList.mapM (·.toString)
  return String.join rendered

/-- The canonical per-module compiler, reusable by the batch driver in this process. -/
public def compile_manifest (module_name source destination : String) : EIO CompileError Unit := do
  let contents ← run_phase .read_source (IO.FS.readFile source)
  let opts := Internal.getDefaultOptions ()
    |> (warningAsError.set · true)
    |> (·.setBool `linter.unusedVariables true)
    |> (internal.cmdlineSnapshots.set · true)
    |> (Elab.async.set · true)
  let input := Parser.mkInputContext contents source
  let snapshot ← Language.Lean.process (fun header => pure (.ok {
    imports := header.imports
    isModule := header.isModule
    mainModuleName := module_name.toName
    trustLevel := defaultTrustLevel
    opts
  })) none { input with }
  let some parsed := snapshot.result? | do
    let unexpected := snapshot.diagnostics.msgLog
    if unexpected.hasErrors then
      throw (.compiler_failure .parse_header (← diagnostics unexpected))
    let errors := snapshot.metaSnap.get.diagnostics.msgLog
    if errors.hasErrors then
      throw (.manifest_rejected (← diagnostics errors))
    throw (.compiler_failure .parse_header "Lean returned no parsed header")
  let loaded := parsed.processedSnap.get
  unless loaded.result?.isSome do
    throw (.compiler_failure .load_imports (← diagnostics loaded.diagnostics.msgLog))
  let some commands := Language.Lean.waitForFinalCmdState? snapshot
    | throw (.compiler_failure .elaborate "Lean returned no final command state")
  let snapshots := (Language.toSnapshotTree snapshot).getAll
  let messages := snapshots.foldl (fun log item => log ++ item.diagnostics.msgLog) MessageLog.empty
  if messages.hasErrors then
    throw (.manifest_rejected (← diagnostics messages))
  let env ← Linter.recordLints commands.env messages
  let final_opts := commands.scopes[0]!.opts
  run_phase .write_module <|
    writeModule env destination (writeIR := !Compiler.compiler.postponeCompile.get final_opts)

private def phase_json : CompilerPhase → Json
  | .read_source => .str "read_source"
  | .parse_header => .str "parse_header"
  | .load_imports => .str "load_imports"
  | .elaborate => .str "elaborate"
  | .write_module => .str "write_module"

private def receipt : Except CompileError Unit → Json
  | .ok () => Json.mkObj [("status", .str "compiled")]
  | .error (.manifest_rejected diagnostic) =>
    Json.mkObj [("status", .str "declaration_rejected"), ("diagnostic", .str diagnostic)]
  | .error (.compiler_failure phase diagnostic) =>
    Json.mkObj [("status", .str "compiler_failure"), ("phase", phase_json phase),
      ("diagnostic", .str diagnostic)]

public unsafe def initialize_canonical_compiler : IO Unit := do
  enableInitializersExecution
  Internal.setExitOnPanic true

public unsafe def canonical_manifest_main (args : List String) : IO Unit := do
  let [module_name, source, destination, outcome] := args
    | throw (IO.userError "Expected module name, source, destination, and outcome path")
  initialize_canonical_compiler
  let result ← (compile_manifest module_name source destination).toBaseIO
  IO.FS.writeFile outcome (receipt result).compress
