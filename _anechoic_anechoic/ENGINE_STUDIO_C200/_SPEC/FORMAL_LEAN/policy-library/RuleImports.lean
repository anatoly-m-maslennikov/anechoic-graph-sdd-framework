import Lean

/-! Read actual Lean import headers without elaborating any rule bodies. -/

open Lean

def main (args : List String) : IO Unit := do
  let [input, output] := args | throw (IO.userError "Expected rule source and import report paths")
  let sources ← IO.ofExcept ((← IO.ofExcept (Json.parse (← IO.FS.readFile input))).getObj?)
  let mut report := []
  for (name, value) in sources.toList do
    let source ← IO.ofExcept value.getStr?
    let (header, _, messages) ← Parser.parseHeader (Parser.mkInputContext source name)
    if messages.hasErrors then
      let lines ← messages.toList.mapM (m := BaseIO) Message.toString
      throw (IO.userError (String.intercalate "\n" lines))
    let imports := Elab.headerToImports header (includeInit := false)
    report := (name, toJson (imports.toList.map (·.module.toString))) :: report
  IO.FS.writeFile output (Json.mkObj report).compress
