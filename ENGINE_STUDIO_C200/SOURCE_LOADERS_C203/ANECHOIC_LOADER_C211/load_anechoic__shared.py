"""C211 EP23. The Runtime supplies the admitted watcher, capture and C209 writer."""

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    DatabaseCallError,
    DatabaseNotDispatched,
    DatabaseOutcomeUnknown,
)

from .load_anechoic._staging import (
    FAIL_ATTEMPT,
    START_ATTEMPT,
    stage_transaction,
)
from .load_anechoic._types import (
    Capture,
    CapturedChange,
    Change as Change,
    CommitReceipt,
    IngestionIssue,
    LoadError,
    LoadRequest as LoadRequest,
    PipelineReply,
    Removed,
    Scope,
    StagedAtom,
    StagingCommit,
    WatcherAdmission as WatcherAdmission,
)


def _within_roots(roots, path):
    return any(
        path == root or path.startswith(root if root == "/" else root + "/")
        for root in roots
    )


def _admitted(scope, watcher, request):
    if (
        not request.attempt_id.strip()
        or not request.generation.strip()
        or request.previous_generation == request.generation
        or request.basis is not None
        or request.phase not in ("foreground", "continuous")
        or (request.phase == "foreground")
        != (request.previous_generation is None)
        or request.scope != scope
        or request.scope != watcher.scope
        or request.watcher_id != watcher.watcher_id
    ):
        return False
    exact = watcher.project_declaration
    if request.phase == "foreground":
        if request.covered_paths != watcher.coverage:
            return False
    elif not all(
        path == exact or _within_roots(watcher.roots, path)
        for path in request.covered_paths
    ):
        return False
    directories = tuple(
        path for path in request.covered_paths if path != exact
    )
    return all(
        change.kind in ("created", "changed", "removed", "renamed")
        and (change.to_path is not None) == (change.kind == "renamed")
        and all(
            (path == exact and exact in request.covered_paths)
            or _within_roots(directories, path)
            for path in change.paths
        )
        for change in request.changes
    )


def _capture_matches(request, captured):
    if (
        not isinstance(captured, Capture)
        or any(
            not isinstance(item, CapturedChange) for item in captured.changes
        )
        or (
            request.phase == "foreground"
            and captured.enumerated_roots != request.covered_paths
        )
        or tuple(item.change for item in captured.changes) != request.changes
    ):
        return False
    for item in captured.changes:
        change, carrier = item.change, item.carrier
        if change.kind == "removed":
            if (
                not isinstance(carrier, Removed)
                or carrier.filepath != change.path
            ):
                return False
            continue
        expected = change.to_path if change.kind == "renamed" else change.path
        if (
            expected is None
            or not isinstance(carrier, (StagedAtom, IngestionIssue))
            or carrier.filepath != expected
            or carrier.filename != expected.rsplit("/", 1)[-1]
        ):
            return False
        if isinstance(carrier, IngestionIssue) and (
            not carrier.code.strip() or not carrier.message.strip()
        ):
            return False
    return True


def _writer_admitted(writer, statement_grant, batch_grant, scope):
    if (
        type(statement_grant) is not AdmissionContext
        or type(batch_grant) is not BatchAdmissionContext
    ):
        return False
    return (
        writer.mode == "RW"
        and Scope(writer.project, writer.runtime, writer.instance_id) == scope
        and writer.original_component == "C211"
        and statement_grant.operation
        == batch_grant.operation
        == "load_anechoic"
        and statement_grant.authority_ref != batch_grant.authority_ref
        and all(
            getattr(writer, key) == getattr(grant, key)
            for grant in (statement_grant, batch_grant)
            for key in (
                "project",
                "runtime",
                "instance_id",
                "database",
                "storage_id",
                "original_component",
            )
        )
        and statement_grant.target == batch_grant.target
    )


def _commit(transaction_id, operation):
    try:
        reply = operation()
    except DatabaseOutcomeUnknown as err:
        raise LoadError("commit_outcome_unknown", cause=err) from err
    except DatabaseNotDispatched as err:
        raise LoadError("server_unavailable", cause=err) from err
    except DatabaseCallError as err:
        code = (
            "required_request_refused"
            if err.code == "invalid_input"
            else err.code
        )
        raise LoadError(code, cause=err) from err
    except ValueError as err:
        raise LoadError("wrong_database_request", cause=err) from err
    outcome = reply["outcome"]
    return CommitReceipt(
        outcome["connection_id"], transaction_id, outcome["commit_id"]
    )


def _load_anechoic(
    adapter,
    writer,
    watcher,
    request,
    capture=None,
    *,
    statement_grant,
    batch_grant,
):
    """Exception-based internal implementation of one admitted watcher batch."""
    if not _admitted(watcher.scope, watcher, request) or not _writer_admitted(
        writer, statement_grant, batch_grant, request.scope
    ):
        raise LoadError("invalid_input")
    if capture is None:
        from .load_anechoic._file_capture import FileCapture

        capture = FileCapture(watcher)

    def attempt_write(suffix, sql):
        transaction = f"{request.attempt_id}/{suffix}"
        return _commit(
            transaction,
            lambda: adapter.write_sql(
                writer,
                transaction,
                transaction,
                sql,
                [request.attempt_id],
                context=statement_grant,
            ),
        )

    started = attempt_write("start", START_ATTEMPT)
    try:
        try:
            captured = capture(request)
        except OSError as err:
            raise LoadError("read_source", cause=err) from err
        if not _capture_matches(request, captured):
            raise LoadError("invalid_capture")
        transaction = f"{request.attempt_id}/stage"
        try:
            statements = stage_transaction(request, captured.changes)
        except (ValueError, TypeError) as err:
            raise LoadError("invalid_capture", cause=err) from err
        staged = _commit(
            transaction,
            lambda: adapter.write_sql(
                writer,
                transaction,
                transaction,
                statements=statements,
                batch_context=batch_grant,
            ),
        )
    except LoadError as err:
        confirmed = (started,)
        additional = ()
        if not err.is_unknown:
            try:
                confirmed += (attempt_write("failed", FAIL_ATTEMPT),)
            except LoadError as marker_error:
                additional = (marker_error,)
        raise LoadError(
            err.code,
            cause=err.cause,
            confirmed_effects=confirmed,
            additional_errors=additional,
        ) from err
    issue_paths = tuple(
        dict.fromkeys(
            item.carrier.filepath
            for item in captured.changes
            if isinstance(item.carrier, IngestionIssue)
        )
    )
    return StagingCommit(request, staged, issue_paths, (started, staged))


def load_anechoic(
    adapter,
    writer,
    watcher,
    request,
    capture=None,
    *,
    statement_grant,
    batch_grant,
    trace="",
) -> PipelineReply:
    """Return the EP23 pipeline observation, including typed failures and confirmed effects.

    Only domain LoadError is converted; unexpected Python defects must remain visible.
    """
    try:
        committed = _load_anechoic(
            adapter,
            writer,
            watcher,
            request,
            capture,
            statement_grant=statement_grant,
            batch_grant=batch_grant,
        )
    except LoadError as error:
        if error.code != "invalid_input":
            error.trace = error.trace if error.trace is not None else trace
        for additional in error.additional_errors:
            additional.trace = (
                additional.trace if additional.trace is not None else trace
            )
        return PipelineReply(
            error=error, confirmed_effects=error.confirmed_effects
        )
    return PipelineReply(
        result=committed, confirmed_effects=committed.confirmed_effects
    )
