import StudioShapes
import FileAuthority

namespace Anechoic.Programmatic.Endpoint

def lifecycleEffectShape (operations : List String) : Shape :=
  let atPath := [("path", Shape.text), ("sha256", digest)]
  .alternatives (operations.map fun operation =>
    let fields := if operation == "move" then atPath ++ [("previous_path", .text)] else atPath
    .record (("operation", .literal operation) :: fields) [])

def lifecycleReceipt (operations : List String) (allowNoEffects : Bool := false) : Shape :=
  let effect := lifecycleEffectShape operations
  .record [("effects", if allowNoEffects then .array effect else .nonemptyArray effect),
    ("read_back", .literalBool true)] []

def lifecycleFileCases (allowPrefix : Bool) : List OutcomeCase :=
  [success [.file], failure [.validation, .sourceRead, .conflict, .io], uncertainty] ++
  (if allowPrefix then [partialResult [.conflict, .io, .outcomeUnknown] [.file]] else [])

inductive LifecycleArgumentToken where
  | nullValue | text (value : String) | boolean (value : Bool) | integer (value : Int)
  | number (encoded : String) | array (length : Nat) | object (length : Nat) | key (name : String)
  deriving DecidableEq, Repr

mutual
private def encodeLifecycleArguments : Value → List LifecycleArgumentToken
    | .nullValue => [.nullValue]
    | .text text => [.text text]
    | .boolean value => [.boolean value]
    | .integer value => [.integer value]
    | .number encoded => [.number encoded]
    | .array entries => .array entries.length :: encodeList entries
    | .object fields => .object fields.length :: encodeObject fields
termination_by structural v => v
private def encodeList : List Value → List LifecycleArgumentToken
    | [] => []
    | first :: tail => encodeLifecycleArguments first ++ encodeList tail
termination_by structural values => values
private def encodeObject : List (String × Value) → List LifecycleArgumentToken
    | [] => []
    | (name, value) :: tail => .key name :: encodeLifecycleArguments value ++ encodeObject tail
termination_by structural fields => fields
end

def normalizedLifecycleInput : Value → Value
  | .nullValue => .object []
  | arguments => arguments

/-- Retain the decoded request without a digest or a fixed JSON depth limit. -/
def lifecycleArguments (arguments : Value) : List LifecycleArgumentToken :=
  encodeLifecycleArguments (normalizedLifecycleInput arguments)

end Anechoic.Programmatic.Endpoint
