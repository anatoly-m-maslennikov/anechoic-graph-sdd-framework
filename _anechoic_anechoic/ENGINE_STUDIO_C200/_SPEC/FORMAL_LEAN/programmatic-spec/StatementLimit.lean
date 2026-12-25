import Lean
import MethodStandards

open Lean

def authoredCommand (command : Syntax) : Bool :=
  ![`Lean.Parser.Command.namespace, `Lean.Parser.Command.end,
    `Lean.Parser.Command.open].contains command.getKind

partial def countCommands (input : Parser.InputContext) (context : Parser.ParserModuleContext)
    (parser : Parser.ModuleParserState) (messages : MessageLog) (count : Nat) : IO Nat := do
  let (command, next, messages) := Parser.parseCommand input context parser messages
  if messages.hasErrors then
    let diagnostics ← messages.toList.mapM (·.toString)
    throw (IO.userError (String.intercalate "\n" diagnostics))
  else if Parser.isTerminalCommand command then pure count
  else
    let increment := if authoredCommand command then 1 else 0
    countCommands input context next messages (count + increment)

def statementCount (env : Environment) (path : String) : IO Nat := do
  let input := Parser.mkInputContext (← IO.FS.readFile path) path
  let (_, parser, messages) ← Parser.parseHeader input
  countCommands input { env, options := {} } parser messages 0

unsafe def main (paths : List String) : IO Unit := do
  if paths.isEmpty then throw (IO.userError "A Lean module path is required")
  initSearchPath (← findSysroot)
  enableInitializersExecution
  let env ← importModules #[{ module := `Lean }] {} (loadExts := true)
  for path in paths do
    let count ← statementCount env path
    let limit := Anechoic.Programmatic.formal_statement_limit
    if count > limit then throw (IO.userError s!"{path}: {count} authored statements exceed cap {limit}")
    IO.println s!"{path}: {count} authored statements"
