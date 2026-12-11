import ReplyChecks

namespace Anechoic.Programmatic.Endpoint
open Lean

/-- The existing C116 factory must register this handler for the declared route. -/
def invoke_tool_binding : Json :=
  match invoke_tool.route with
  | .http method path => Json.mkObj [
      ("contract", toJson (toString ``invoke_tool)), ("method", toJson method), ("path", toJson path),
      ("module", toJson "FEATURE_PROGRAMMATIC.API_BACKEND_C116.shared_api"),
      ("factory", toJson "create_app"), ("handler", toJson "invoke"),
      ("required", toJson (invoke_tool.input.required.map Prod.fst))]
  | _ => .null

def observed_value : Nat → Json → Value
  | 0, _ => .nullValue
  | depth + 1, json =>
    match json with
    | .null => .nullValue
    | .str text => .text text
    | .bool value => .boolean value
    | .num _ => match json.getInt? with
      | .ok value => .integer value
      | .error _ => .number json.compress
    | .arr items => .array (items.toList.map (observed_value depth))
    | .obj fields => .object (fields.toList.map fun (key, value) => (key, observed_value depth value))

def observed_invoke_tool_reply (body : Json) : Except String Reply := do
  if let .ok error := body.getObjVal? "error" then
    if (body.getObjVal? "result").isOk then
      throw "Refusal contains a result"
    let code ← error.getObjValAs? String "code"
    let message ← error.getObjValAs? String "message"
    unless code == "invalid_tool_request" do
      throw s!"Unexpected C116 fault: {code}"
    pure (.refused ⟨.invalidInput, code, message⟩)
  else
    pure (.succeeded (observed_value 64 body))

def check_invoke_tool_call (call : Json) : Except String Json := do
  let request ← call.getObjVal? "request"
  let body ← call.getObjVal? "body"
  let dispatches ← call.getObjValAs? Nat "dispatches"
  let status ← call.getObjValAs? Nat "status"
  let admitted := acceptsRequest invoke_tool (observed_value 64 request)
  let reply ← observed_invoke_tool_reply body
  let reply_valid := acceptsReply invoke_tool reply
  let handling_valid := if admitted then
    status == 200 && dispatches == 1 && replyKind reply == .succeeded
  else
    dispatches == 0 && replyKind reply == .refused
  pure (Json.mkObj [("case", ← call.getObjVal? "case"), ("request_admitted", toJson admitted),
    ("reply_admitted", toJson reply_valid), ("handling_matches", toJson handling_valid),
    ("conforms", toJson (reply_valid && handling_valid))])

end Anechoic.Programmatic.Endpoint

open Lean Anechoic.Programmatic.Endpoint

def main : List String → IO Unit
  | ["binding"] => IO.println invoke_tool_binding.compress
  | ["check", path] => do
    let source ← IO.FS.readFile path
    let result := do
      let payload ← Json.parse source
      let rows ← payload.getArr?
      rows.mapM check_invoke_tool_call
    match result with
    | .ok rows => IO.println (toJson rows).compress
    | .error error => throw (IO.userError error)
  | _ => throw (IO.userError "Use binding or check <observations.json>")
