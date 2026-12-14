import ModelCompilerManifest
import BehaviorTraits.derive_status_from_errors

namespace ModelCompiler

open FormalSpec

structure CompilationIssue where
  attempt_id : String
  detail : ManifestWarning ⊕ BuildError

-- The Canon Processor owns the operational writes. These rows come from the
-- invocation report. They do not serve as evidence of publication.
def compile_issues (attempt_id : String)
    (reply : Report BuildError ManifestWarning) : List CompilationIssue :=
  reply.warnings.map (fun warning => ⟨attempt_id, .inl warning⟩) ++
    reply.errors.filterMap fun error =>
      match error with
      | .compile_failed _ => some ⟨attempt_id, .inr error⟩
      | _ => none

structure AttemptResult where
  attempt_id : String
  status : Status
  errors : List BuildError

def attempt_result (attempt_id : String)
    (reply : Report BuildError ManifestWarning) : AttemptResult :=
  ⟨attempt_id, reply.status, reply.errors⟩

end ModelCompiler
