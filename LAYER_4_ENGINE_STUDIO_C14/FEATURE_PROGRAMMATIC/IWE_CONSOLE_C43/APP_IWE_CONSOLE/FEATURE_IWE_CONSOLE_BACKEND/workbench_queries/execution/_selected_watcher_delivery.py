"""Check watcher receipts against the active selected Project binding."""

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import KernelReadError
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import KernelWriteError
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
    WatcherBatchAck,
    WatcherBatchReply,
    WorkbenchUnavailableError,
)


def watcher_delivery(owner, atom_epoch, batch, events, sequence):
    response = owner._observations(
        owner.instance,
        owner.catalog_id,
        atom_epoch,
        "watcher_batch",
        batch=batch,
        events=events,
        owner_epoch=owner.committed_launch_id,
        delivery_sequence=sequence,
    )
    try:
        status = WatcherBatchReply.model_validate(
            {
                "receipt": response["delivery_receipt"],
                "sql_state": response["sql_state"],
                "delivery_state": response["delivery_state"],
            }
        )
    except (KeyError, TypeError, ValueError) as error:
        raise WorkbenchUnavailableError(
            "Invalid selected watcher receipt"
        ) from error
    receipt = status.receipt
    if (
        response.get("basis")
        != (owner.instance, owner.catalog_id, atom_epoch, "watcher_batch")
        or receipt.instance_id != owner.instance
        or receipt.manifest_sha256 != owner.binding.selection.manifest_sha256
        or receipt.owner_epoch != owner.committed_launch_id
        or receipt.delivery_sequence != sequence
        or receipt.batch_id != batch
    ):
        raise WorkbenchUnavailableError(
            "Selected watcher receipt binding differs"
        )
    return status, response


def acknowledge_watcher(owner, receipt, disposition):
    expected = WatcherBatchAck(receipt=receipt, disposition=disposition)
    try:
        result = WatcherBatchAck.model_validate(
            owner._observations.ack(
                receipt.model_dump(mode="json"), disposition
            )
        )
    except ValueError as error:
        raise WorkbenchUnavailableError(
            "Invalid selected watcher acknowledgement"
        ) from error
    if result != expected:
        raise WorkbenchUnavailableError(
            "Selected watcher acknowledgement binding differs"
        )


def publish_atoms(owner, source, scope, *, watcher_receipt, unconfirmed):
    try:
        basis = owner._read_atom_basis(scope)
        command = basis["capture"]
        if command is None:
            return None
        facts = None
        if watcher_receipt is not None:
            status, facts = owner._watcher_delivery(
                basis["atom_epoch"],
                watcher_receipt.batch_id,
                scope["events"],
                watcher_receipt.delivery_sequence,
            )
            if (
                status.receipt != watcher_receipt
                or status.delivery_state != "active"
                or status.sql_state != "uncommitted"
                or facts.get("batch") != watcher_receipt.batch_id
                or "watcher" not in facts
            ):
                raise WorkbenchUnavailableError(
                    "Selected watcher facts are unavailable"
                )
        receipt = owner._publish(
            source,
            "atom_publication",
            command,
            {
                "catalog_generation": basis["catalog_generation"],
                "atom_epoch": basis["atom_epoch"],
                "scope": scope,
                "operation": command["operation"],
                "paths": command.get("paths", []),
            },
            facts=facts,
        )
        if (
            receipt["catalog_generation"] != owner.catalog_id
            or receipt["atom_epoch"] != basis["atom_epoch"] + 1
        ):
            error = (
                unconfirmed
                if watcher_receipt is not None
                else WorkbenchUnavailableError
            )
            raise error("C115 Atom commit receipt differs from its basis")
        return receipt
    except (KernelReadError, KernelWriteError) as error:
        code = (
            error.code
            if isinstance(error, KernelReadError)
            else (None if error.outcome_unknown else error.receipt.get("code"))
        )
        if code == "stale_projection_basis":
            raise StaleProjectionBasis(str(error)) from error
        raise WorkbenchUnavailableError(str(error)) from error
