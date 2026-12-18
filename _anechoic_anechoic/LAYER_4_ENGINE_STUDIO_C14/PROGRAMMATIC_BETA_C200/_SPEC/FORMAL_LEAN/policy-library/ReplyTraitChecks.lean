import ModelCompilerManifest

open FormalSpec FormalSpec.Api ModelCompiler

private def succeeded : Reply (CallError BuildFailure) Warning :=
  { result := .success, warnings := [⟨"Manifest skipped", none⟩] }

private def failed : Reply (CallError BuildFailure) Warning :=
  { result := .fail ⟨.internal_error (.database (.table_write_failed ⟨"canon", "mrt_model"⟩ "tx"))
      "trace", []⟩ }

private def uncertain : Reply (CallError BuildFailure) Warning :=
  { result := .fail ⟨.internal_error .compile_failed "build trace",
      [.internal_error (.database (.commit_outcome_unknown "tx")) "commit trace"]⟩
    warnings := [⟨"Manifest skipped", none⟩] }

theorem unknown_commit_preserves_settlement :
    uncertain.settlement Contract.is_unknown_commit = .unknown := by decide

#guard Contract.accepts_build_reply "attempt-1" .succeeded ⟨"attempt-1", succeeded⟩
#guard !Contract.accepts_build_reply "attempt-1" .succeeded ⟨"attempt-2", succeeded⟩
#guard !Contract.accepts_build_reply "" .succeeded ⟨"", succeeded⟩
#guard Contract.accepts_build_reply "attempt-1" .failed ⟨"attempt-1", failed⟩
#guard !Contract.accepts_build_reply "attempt-1" .failed ⟨"attempt-2", failed⟩
#guard Contract.accepts_build_reply "attempt-1" .unknown ⟨"attempt-1", uncertain⟩
#guard !Contract.accepts_build_reply "attempt-1" .failed ⟨"attempt-1", uncertain⟩
#guard !Contract.accepts_build_reply "attempt-1" .succeeded ⟨"attempt-1", uncertain⟩
#guard !Contract.accepts_build_reply "attempt-1" .unknown ⟨"attempt-1", failed⟩

#guard
  let present : ForwardObservation (ReplyObservation String) := .received ⟨"call", "owner failure"⟩
  let forward := fun observed : ForwardObservation (ReplyObservation String) =>
    observed.deliver (fun receipt => receipt.accept "call" (fun _ => true)) "refused" "unknown"
  forward present == "owner failure" &&
    forward (.received ⟨"foreign", "owner success"⟩) == "unknown" &&
    forward .terminal_unavailable == "unknown" &&
    forward .not_dispatched == "refused"
