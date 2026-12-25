import Inventory
import RoutePolicy
import RebuildTargets

namespace Anechoic.Programmatic.Endpoint

def uniqueNames (names : List String) : Bool :=
  names.eraseDups.length == names.length && names.all fun name => !name.isEmpty

def resolve (name : String) : Option Shape :=
  (workbenchShapes.find? (fun entry => entry.1 == name)).map Prod.snd

def validShape : Nat → Shape → Bool
  | 0, _ => false
  | fuel + 1, shape =>
    match shape with
    | .array item | .nonemptyArray item | .dictionary item => validShape fuel item
    | .tuple items => items.all (validShape fuel)
    | .alternatives items => !items.isEmpty && items.all (validShape fuel)
    | .enum values => !values.isEmpty && uniqueNames values
    | .range minimum maximum => minimum <= maximum
    | .record required optional =>
      let fields := required ++ optional
      uniqueNames (fields.map Prod.fst) && fields.all fun field => validShape fuel field.2
    | .ref name => (resolve name).any (validShape fuel)
    | _ => true

def conforms : Nat → Shape → Value → Bool
  | 0, _, _ => false
  | fuel + 1, shape, value =>
    match shape, value with
    | .json, _ => true
    | .text, .text _ | .boolean, .boolean _ | .nullValue, .nullValue => true
    | .atomRevisionRef, .text value => AtomPolicy.validAtomRevisionRef value
    | .u64, .integer n => 0 <= n && n <= 18446744073709551615
    | .i64, .integer n => -9223372036854775808 <= n && n <= 9223372036854775807
    | .range low high, .integer n => Int.ofNat low <= n && n <= Int.ofNat high
    | .literal expected, .text value => expected == value
    | .literalBool expected, .boolean value => expected == value
    | .enum values, .text value => values.contains value
    | .array item, .array items => items.all (conforms fuel item)
    | .nonemptyArray item, .array items => !items.isEmpty && items.all (conforms fuel item)
    | .tuple shapes, .array items =>
      shapes.length == items.length && (shapes.zip items).all fun pair => conforms fuel pair.1 pair.2
    | .dictionary item, .object fields =>
      uniqueNames (fields.map Prod.fst) && fields.all fun field => conforms fuel item field.2
    | .record required optional, .object fields =>
      uniqueNames (fields.map Prod.fst) &&
        required.all (fun field => fields.any (fun supplied => field.1 == supplied.1)) &&
        fields.all fun supplied =>
          ((required ++ optional).find? (fun field => field.1 == supplied.1)).any
            (fun schema => conforms fuel schema.2 supplied.2)
    | .alternatives items, value => items.any (fun item => conforms fuel item value)
    | .ref name, value => (resolve name).any (fun schema => conforms fuel schema value)
    | _, _ => false

def witness : Nat → Shape → Option Value
  | 0, _ => none
  | fuel + 1, shape =>
    match shape with
    | .text => some (.text "value")
    | .atomRevisionRef => some (.text "AN-S-100@1")
    | .boolean => some (.boolean false)
    | .u64 | .i64 => some (.integer 0)
    | .nullValue | .json => some .nullValue
    | .literal text => some (.text text)
    | .literalBool value => some (.boolean value)
    | .enum values => values.head?.map Value.text
    | .range low _ => some (.integer (Int.ofNat low))
    | .array _ => some (.array [])
    | .nonemptyArray item => (witness fuel item).map (fun value => .array [value])
    | .tuple items => (items.mapM (witness fuel)).map Value.array
    | .dictionary _ => some (.object [])
    | .record required _ => (required.mapM fun field : String × Shape =>
        (witness fuel field.2).map (fun value => (field.1, value))).map Value.object
    | .alternatives choices => choices.findSome? (witness fuel)
    | .ref name => (resolve name).bind (witness fuel)

def validDefault (shape : Shape) : Default → Bool
  | .number value => conforms 32 shape (.integer (Int.ofNat value))
  | .text value => conforms 32 shape (.text value)
  | .boolean value => conforms 32 shape (.boolean value)
  | .nullValue => conforms 32 shape .nullValue
  | .emptyObject => conforms 32 shape (.object [])
  | .emptyArray => conforms 32 shape (.array [])
  | .autoPageSize => [100, 1000].all fun value => conforms 32 shape (.integer value)

def inputShape (request : Input) : Shape := .record request.required request.optional

def validInput (request : Input) : Bool :=
  validShape 32 (inputShape request) && uniqueNames (request.defaults.map Prod.fst) &&
    request.defaults.all fun (name, value) =>
      (request.optional.find? (fun field => field.1 == name)).any fun field =>
        validDefault field.2 value

def acceptsRequest (spec : Contract) (value : Value) : Bool :=
  conforms 32 (inputShape spec.input) value &&
    if spec.work == .explicitRebuild || (spec.owner == .engineRuntime && spec.name == "request_data_rebuild") then
      match value with
      | .object fields => match (fields.find? (fun field => field.1 == "target")).map Prod.snd with
        | some (.text target) => admitsDataRebuildTarget target
        | _ => false
      | _ => false
    else true

def validCase (outcome : OutcomeCase) : Bool :=
  let has_failures := !outcome.faults.isEmpty || !outcome.database_failures.isEmpty
  (outcome.faults.all fun | .database _ => false | _ => true) &&
  (outcome.database_failures.all fun kind => databaseFailureSettlement kind == outcome.kind) &&
  match outcome.kind with
  | .succeeded => !has_failures
  | .partiallySucceeded => has_failures && !outcome.effects.isEmpty
  | .refused | .failed | .unknown => has_failures && outcome.effects.isEmpty

def validSuccessEffects (spec : Contract) : Bool :=
  if spec.success_effects.isEmpty then true else
    let settlement : Shape → Option String := fun shape => do
      let .record required _ := shape | none
      let (_, .literal tag) ← required.find? (·.1 == "settlement") | none
      some tag
    match spec.output, spec.success_effects.mapM (settlement ∘ SuccessEffectCase.output) with
    | .alternatives outputs, some tags =>
      uniqueNames tags && outputs.mapM settlement == some tags &&
        (observedCase spec .succeeded).any (fun outcome =>
          outcome.effects == (spec.success_effects.flatMap (·.effects)).eraseDups)
    | _, _ => false

def confirmedSuccessEffects (spec : Contract) (output : Value) : Option (List Effect) :=
  if !conforms 32 spec.output output then none
  else if spec.success_effects.isEmpty then (observedCase spec .succeeded).map (·.effects)
  else if !validSuccessEffects spec then none
  else
    match spec.success_effects.filter (fun outcome => conforms 32 outcome.output output) with
    | [outcome] => some outcome.effects
    | _ => none

def validContract (spec : Contract) : Bool :=
  permitsWork spec.owner spec.work && validDelegation spec && !spec.callers.isEmpty && validInput spec.input &&
    validShape 32 spec.output && validSuccessEffects spec && spec.cases.all validCase &&
    spec.cases.any (fun branch => branch.kind == .succeeded) &&
    spec.cases.any (fun branch => branch.kind == .refused) &&
    (spec.cases.map (·.kind)).eraseDups.length == spec.cases.length

def schemaWitnesses (spec : Contract) : Bool :=
  let request := inputShape spec.input
  (witness 32 request).any (acceptsRequest spec) &&
  (witness 32 spec.output).any (conforms 32 spec.output)

end Anechoic.Programmatic.Endpoint
