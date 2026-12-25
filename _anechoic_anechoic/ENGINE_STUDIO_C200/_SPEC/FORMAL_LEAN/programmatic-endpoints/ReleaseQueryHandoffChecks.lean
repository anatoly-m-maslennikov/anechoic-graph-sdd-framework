import ReleaseQueryHandoff

namespace Anechoic.Programmatic.Endpoint.ReleaseQuery

open FormalSpec.Api

#guard c221Access.imports == [.db_adapter .ro] && c221Access.calls.isEmpty
#guard queryOwner.side_effects.declared.isEmpty && queryOwner.delegated_effects.isEmpty
#guard acceptsRequest admittedQuery (.object [("sql", .text "SELECT 1")])
#guard !acceptsRequest admittedQuery (.object [("sql", .text "SELECT 1"), ("save", .boolean true)])
#guard !acceptsRequest admittedQuery (.object [("sql", .text "SELECT 1"), ("result_delivery", .text "file")])
#guard !acceptsRequest admittedQuery (.object [("sql", .text "SELECT 1"), ("page_size", .integer 10)])

private def request : QueryRequest :=
  ⟨resultTestScope, "release-probe", ⟨.object [("sql", .text "SELECT 1")], by decide⟩⟩

private def failure : QueryOutcome := ⟨resultTestScope, request.exchange,
  ⟨.failed ⟨.sql, "query_failed", "Query failed"⟩, by decide⟩⟩

#guard correlates request failure && replyKind failure.reply.val == .failed
#guard !correlates request { failure with exchange := "foreign" }
#guard !correlates request { failure with scope := { resultTestScope with instanceId := "other" } }

end Anechoic.Programmatic.Endpoint.ReleaseQuery
