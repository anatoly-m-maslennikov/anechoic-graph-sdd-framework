import Autoform.Generated.C209Receipt
import DbServer

open Autoform.Core
open Anechoic.Programmatic.Endpoint

private def runReceipt (expectedConnection expectedTransaction connection transaction commit settlement : String) : EResult :=
  runFunc Autoform.Generated.C209Receipt.program 30
    "_c209_receipt.py:<module>.write_receipt_matches"
    [.str expectedConnection, .str expectedTransaction, .str connection,
     .str transaction, .str commit, .str settlement]

private def agrees (expectedConnection expectedTransaction connection transaction commit settlement : String) : Prop :=
  runReceipt expectedConnection expectedTransaction connection transaction commit settlement =
    .val (.bool (writeReceiptMatches expectedConnection expectedTransaction connection transaction commit settlement))

set_option maxRecDepth 10000 in
set_option maxHeartbeats 2000000 in
theorem c209_receipt_cases :
    agrees "conn" "tx" "conn" "tx" "commit" "committed" ∧
    agrees "conn" "tx" "other" "tx" "commit" "committed" ∧
    agrees "conn" "tx" "conn" "other" "commit" "committed" ∧
    agrees "conn" "tx" "conn" "tx" "" "committed" ∧
    agrees "conn" "tx" "conn" "tx" "commit" "rolled_back" ∧
    agrees "接続" "取引" "接続" "取引" "確定" "committed" :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl⟩

#print axioms c209_receipt_cases
