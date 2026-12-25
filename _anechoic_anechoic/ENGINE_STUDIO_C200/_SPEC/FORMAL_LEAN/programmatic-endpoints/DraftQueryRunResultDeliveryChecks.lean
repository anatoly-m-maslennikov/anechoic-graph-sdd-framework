import DraftQueryRunResultDelivery

namespace Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery

open FormalSpec.Api

private def project : String := "/selected/project"
private def resultId : String := "run-42"
private def csv : CsvDelivery :=
  ⟨project, ".anechoic_tmp/query_results/run-42.csv", "csv", true⟩

#guard isSelectedCsv project resultId csv
#guard !isSelectedCsv "/another/project" resultId csv
#guard !isSelectedCsv project "other" csv
#guard !isSelectedCsv project resultId { csv with complete := false }
#guard !isSelectedCsv project resultId { csv with relativePath := ".anechoic_tmp/workbench/query_results/run-42.csv" }
#guard select 4096 resultId == .csv_file csv.relativePath
#guard select 1048576 resultId == .csv_file csv.relativePath

private def writer (delivery : Delivery) : DeliveryResult := .delivered delivery
private def failedWriter (_ : Delivery) : DeliveryResult := .failed

#guard settleOnce writer 4095 resultId == .delivered .inline_json_matrix
#guard settleOnce writer 4096 resultId == .delivered (.csv_file csv.relativePath)
#guard settleOnce failedWriter 4096 resultId == .failed
#guard draftInput == admittedQuery.input
#guard !draftInput.required.any (fun field => field.1 == "result_file")
#guard futureTraceCases.head? == some ("stage1-query-001", "query.inline_read_only")
#guard futureTraceCases.length == 6

end Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery
