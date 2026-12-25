import ReleaseGatewayContracts

/-! Draft-only receipt boundary for C207 query result delivery.

This models neither filesystem containment nor CSV serialization.  The runtime
may select the file answer only after observing the scoped writer receipt. -/
namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

abbrev DraftRelativeResultDirectory : String := ".anechoic_tmp/query_results"
def draftDeliveryBoundary : Nat := 4096

structure DraftResultFile where
  path : String
  format : String
  deriving Repr, DecidableEq

/- Internal constructors are not client discriminants.  The runtime encoding is
   either the unchanged matrix dictionary or exactly `{result_file: {path,
   format: "csv"}}`. -/
inductive DraftQueryDelivery (Matrix : Type) where
  | unchangedMatrix (matrix : Matrix)
  | resultFile (file : DraftResultFile)
  | terminalDeliveryError

structure ObservedScopedWriterReceipt where
  selectedProject : String
  relativePath : String
  format : String
  complete : Bool
  deriving Repr, DecidableEq

/- C207 can request this scoped C210 port; it cannot substitute raw OS calls. -/
structure ScopedC210WriterPort where
  observedReceipt : ObservedScopedWriterReceipt → Bool

/- This is a receipt-shape predicate, not an OS or serializer proof. -/
def permitsDraftCsvAnswer (receipt : ObservedScopedWriterReceipt) : Bool :=
  !receipt.selectedProject.trimAscii.isEmpty &&
    receipt.relativePath.startsWith DraftRelativeResultDirectory &&
    receipt.format == "csv" && receipt.complete

def selectDraftQueryDelivery {Matrix : Type} (writer : ScopedC210WriterPort)
    (matrix : Matrix) (utf8Bytes : Nat) (receipt : Option ObservedScopedWriterReceipt) :
    DraftQueryDelivery Matrix :=
  if utf8Bytes < draftDeliveryBoundary then .unchangedMatrix matrix
  else match receipt with
    | some observed => if writer.observedReceipt observed && permitsDraftCsvAnswer observed then
        .resultFile ⟨observed.relativePath, "csv"⟩
      else .terminalDeliveryError
    | none => .terminalDeliveryError

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
