import ReleaseQueryHandoff

/-! Draft AN-S-5382@7 only.  The Active Stage 1 release remains inline-only.
    `jsonUtf8Bytes` is a value supplied by the JSON serializer boundary; this
    model specifies its use and does not claim to prove Python serialization. -/
namespace Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery

open FormalSpec.Api

abbrev inlineLimitBytes : Nat := 4096

/-- Reuses the verified admitted input to preserve the selected-project native
RO handoff. Its existing inline literal is not a CSV-selection capability. -/
def draftInput : Input := admittedQuery.input

def jsonMatrix : Shape := admittedQuery.output

def csvFile : Shape :=
  .record [("result_file", .record [("path", .text), ("format", .literal "csv")] [])] []

/-- One complete result has exactly one of the two successful representations. -/
def draftQueryRun : Contract :=
  { endpointContract queryRun with
    input := draftInput
    output := .alternatives [jsonMatrix, csvFile]
    cases := [success, failure [.sql, .io, .delivery], uncertainty] }

inductive Delivery where
  | inline_json_matrix
  | csv_file (relativePath : String)
  deriving DecidableEq, Repr

/-- Serializer-owned byte count, measured on the compact UTF-8 `json_matrix`
payload and excluding any MCP envelope. -/
def select (jsonUtf8Bytes : Nat) (resultId : String) : Delivery :=
  if jsonUtf8Bytes < inlineLimitBytes then .inline_json_matrix
  else .csv_file s!".anechoic_tmp/query_results/{resultId}.csv"

/-- The CSV destination is under the already selected Project only; no root is
accepted from the request and this declaration grants no filesystem authority. -/
structure CsvDelivery where
  selectedProject : String
  relativePath : String
  format : String
  complete : Bool
  deriving DecidableEq, Repr

def isSelectedCsv (project resultId : String) (delivery : CsvDelivery) : Bool :=
  !project.isEmpty && delivery.selectedProject == project &&
    delivery.relativePath == s!".anechoic_tmp/query_results/{resultId}.csv" &&
    delivery.format == "csv" && delivery.complete

inductive DeliveryResult where
  | delivered (delivery : Delivery)
  | failed
  deriving DecidableEq, Repr

/-- One invocation has one delivery attempt. A failure is terminal: this model
contains no retry, retained-result, page, or export transition. -/
def settleOnce (write : Delivery → DeliveryResult) (jsonUtf8Bytes : Nat)
    (resultId : String) : DeliveryResult :=
  write (select jsonUtf8Bytes resultId)

def noReplay (attempts : List Delivery) : Bool := attempts.length <= 1

/-- Promotion-only replacement plan for `ReleaseEffectTrace`: branch cases are
alternatives, not predecessor steps. The current Active renderer is untouched
while this Draft is unpromoted. -/
def futureTraceCases : List (String × String) :=
  [("stage1-query-001", "query.inline_read_only"),
   ("stage1-query-001-csv", "query.complete_csv"),
   ("stage1-create-002", "authoring.create"),
   ("stage1-status-003", "status.change"),
   ("stage1-revise-004", "authoring.derived_revision"),
   ("stage1-copy-005", "authoring.derived_copy")]

#guard select 0 "r" == .inline_json_matrix
#guard select 4095 "r" == .inline_json_matrix
#guard select 4096 "r" == .csv_file ".anechoic_tmp/query_results/r.csv"
#guard select 262144 "r" == .csv_file ".anechoic_tmp/query_results/r.csv"
#guard draftInput == admittedQuery.input
#guard draftInput.optional.any (fun field => field.1 == "result_format")
#guard noReplay [] && noReplay [.inline_json_matrix] && !noReplay [.inline_json_matrix, .inline_json_matrix]
#guard futureTraceCases.map Prod.fst == ["stage1-query-001", "stage1-query-001-csv",
  "stage1-create-002", "stage1-status-003", "stage1-revise-004", "stage1-copy-005"]

/-- Promotion-time generated-trace field. The formal Draft specifies only its
shape and branch placement; the execution harness must generate its content. -/
structure CsvFixture where
  sql : String
  columns : List String
  rows : List (List String)
  deriving DecidableEq, Repr

def csvFixtureField (variant : String) : Option String :=
  if variant == "query.complete_csv" then some "csv_fixture" else none

#guard csvFixtureField "query.inline_read_only" == none
#guard csvFixtureField "query.complete_csv" == some "csv_fixture"

end Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery
