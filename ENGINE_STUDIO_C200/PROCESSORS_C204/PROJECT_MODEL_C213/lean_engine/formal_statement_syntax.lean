import Lean

namespace Anechoic.FormalStatementSyntax

open Lean

structure Statement where
  slot : String
  tokens : Array String
  text : String
  line : Nat
  deriving ToJson

private partial def tokens : Syntax → Array String
  | .atom _ value => #[value]
  | .ident _ raw _ _ => #[raw.toString]
  | .node _ kind args =>
    #[s!"<{kind}>"] ++ args.foldl (fun result child => result ++ tokens child) #[] ++ #["</>"]
  | .missing => #[]

private partial def has_fields (stx : Syntax) : Bool :=
  stx.isOfKind `Lean.Parser.Term.structInstField || stx.getArgs.any has_fields

private def statement (input : Parser.InputContext) (slot : String) (stx : Syntax) : Option Statement := do
  let first ← stx.getPos?
  let last ← stx.getTailPos?
  return ⟨slot, tokens stx, first.extract input.fileMap.source last, (input.fileMap.toPosition first).line⟩

private partial def statements (input : Parser.InputContext) (stx : Syntax)
    (path : List String := []) : Array Statement := Id.run do
  if stx.isOfKind `Lean.Parser.Term.structInstField then
    let field := (stx[0].getPos?.bind fun first =>
      stx[0].getTailPos?.map (first.extract input.fileMap.source)).getD ""
    let path := path ++ [field]
    if !stx.getArgs.any has_fields then
      return (statement input (String.intercalate "." path) stx).toArray
    return stx.getArgs.flatMap (fun child => statements input child path)
  if stx.isOfKind `Lean.Parser.Command.declValSimple && !has_fields stx then
    return (statement input "declaration body" stx).toArray
  return stx.getArgs.flatMap (fun child => statements input child path)

def collect (env : Environment) (options : Options) (name code : String) :
    Except String (Array Statement) := do
  let input := Parser.mkInputContext code name
  let mut state : Parser.ModuleParserState := {}
  let mut result := #[]
  repeat
    let (command, next, messages) := Parser.parseCommand input { env, options } state {}
    if messages.hasErrors then throw s!"{name}: could not parse formal statements"
    if command.isOfKind `Lean.Parser.Command.eoi then break
    result := result ++ statements input command
    state := next
  return result

end Anechoic.FormalStatementSyntax
