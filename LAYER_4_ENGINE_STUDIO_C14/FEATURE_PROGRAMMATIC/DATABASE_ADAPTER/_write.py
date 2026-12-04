"""Write protocol and sealed typed publication upload."""

from hashlib import sha256
from http.client import HTTPException
from itertools import chain
import json
import time

from . import _transport
from .framing import CAPTURE_PART_BYTES, capture_parts


class KernelWriteError(RuntimeError):
    def __init__(self, message, *, receipt=None, outcome_unknown=None):
        super().__init__(message)
        self.receipt = receipt or {}
        self.outcome_unknown = (
            True if outcome_unknown is None else outcome_unknown
        )


class WriteProtocol:
    def __init__(self, socket_path, instance_id, *, headers):
        self.socket_path = socket_path
        self.instance_id = instance_id
        self._headers = {"Content-Type": "application/json", **headers}

    def operation(self, name, args, kwargs):
        """Run a Workbench operation through the admitted RW interface."""
        return self._write(
            {
                "instance_id": self.instance_id,
                "operation": name,
                "args": args,
                "kwargs": kwargs,
            },
            path="/database",
        )

    def _stage_spec(self, manifest_sha256, generation, operation, **fields):
        """Write one bounded batch to a Beta Project's Spec staging scope."""
        return self._write(
            {
                "instance_id": self.instance_id,
                "manifest_sha256": manifest_sha256,
                "generation": generation,
                "operation": operation,
                **fields,
            }
        )

    def execute(self, statements):
        result = self._write(
            {"instance_id": self.instance_id, "statements": statements}
        )
        executed = result.get("executed")
        if type(executed) is not int or executed != len(statements):
            raise KernelWriteError("Kernel returned invalid write count")
        return executed

    def _write(self, payload, *, path="/database/write"):
        """A commit error can hide rollback failure or an earlier commit.

        Only an exact pre-commit refusal envelope settles the call.
        """
        request = json.dumps(
            payload, ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
        try:
            status, raw = _transport.post_json(
                self.socket_path,
                path,
                request,
                self._headers,
            )
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise ValueError("Invalid response envelope")
            if status != 200 or "error" in result:
                fault = result.get("error", {})
                if not isinstance(fault, dict):
                    raise ValueError("Invalid error envelope")
                refusal = (
                    path.rsplit("/", 1)[-1] in {"stage", "seal", "discard"}
                    and set(result) == {"error"}
                    and set(fault) == {"code", "message"}
                    and isinstance(fault["message"], str)
                    and (status, fault["code"])
                    in {
                        (400, "value_error"),
                        (403, "database_grant_denied"),
                        (409, "stale_projection_basis"),
                    }
                )
                raise KernelWriteError(
                    str(fault.get("message", "Kernel write failed")),
                    receipt=fault,
                    outcome_unknown=not refusal,
                )
            value = result["result"]
            if not isinstance(value, dict):
                raise ValueError("Invalid result")
            return value
        except (
            HTTPException,
            OSError,
            ValueError,
            TypeError,
            KeyError,
        ) as error:
            failure = KernelWriteError(
                "Cannot write the admitted Project through the Kernel"
            )
            failure.observed_ns = time.monotonic_ns()
            raise failure from error


class KernelWrite:
    """Current SQL staging with its existing private write bearer."""

    def __init__(self, socket_path, instance_id, *, write_grant):
        if not isinstance(write_grant, str) or not write_grant:
            raise ValueError("A write grant is required")
        self.write_grant = write_grant
        self._writer = WriteProtocol(
            socket_path,
            instance_id,
            headers={"Authorization": f"Bearer {write_grant}"},
        )

    def execute(self, statements):
        return self._writer.execute(statements)

    def _stage_spec(self, manifest_sha256, generation, operation, **fields):
        return self._writer._stage_spec(
            manifest_sha256, generation, operation, **fields
        )


def stage_spec_batch(
    socket_path,
    instance_id,
    manifest_sha256,
    generation,
    operation,
    *,
    write_grant,
    **fields,
):
    """Submit a bounded write to the bound Beta Project's Spec staging scope."""
    if "timeout" in fields:
        raise TypeError("Spec staging does not accept a timeout")
    try:
        return KernelWrite(
            socket_path, instance_id, write_grant=write_grant
        )._stage_spec(manifest_sha256, generation, operation, **fields)
    except KernelWriteError as error:
        raise ValueError(str(error)) from error


class PublicationUpload:
    """One typed publication generation, scoped to an operation grant."""

    def __init__(self, writer, path, generation, *, allowance=None):
        self._writer = writer
        self._path = path
        self._generation = generation
        self._count = 0
        self._bytes = 0
        self._digest = sha256()
        self._tail = b""
        self.outcome_unknown = False
        self._failed = False
        self.needs_discard = False
        self._allowance = allowance
        self._max_parts = 8192 if allowance is None else allowance["max_parts"]
        self._max_bytes = (
            self._max_parts * CAPTURE_PART_BYTES
            if allowance is None
            else allowance["max_bytes"]
        )

    def _call(self, action, **fields):
        if self._failed:
            raise KernelWriteError(
                "This publication upload has failed",
                outcome_unknown=self.outcome_unknown,
            )
        if action in {"stage", "seal"}:
            self.needs_discard = True
        try:
            return self._writer._write(
                {
                    "instance_id": self._writer.instance_id,
                    "generation": self._generation,
                    **fields,
                },
                path=f"{self._path}/{action}",
            )
        except KernelWriteError as error:
            self._failed = True
            self.outcome_unknown = error.outcome_unknown
            raise
        except BaseException:
            self._failed = True
            self.outcome_unknown = True
            raise

    def _phase(self, action, status, **fields):
        if self._call(action, **fields) != {
            "generation": self._generation,
            "status": status,
        }:
            self._failed = True
            self.outcome_unknown = True
            raise KernelWriteError(f"Invalid publication {action} receipt")

    def _stage(self, part):
        if (
            self._count >= self._max_parts
            or self._bytes + len(part) > self._max_bytes
        ):
            limit = (
                "512 MiB publication upload limit"
                if self._allowance is None
                else "admitted rebuild publication upload limit"
            )
            self._failed = True
            raise KernelWriteError(
                f"Capture exceeds the {limit}", outcome_unknown=False
            )
        fields = {"ordinal": self._count, "payload": list(part)}
        if self._count == 0 and self._allowance is not None:
            fields["allowance"] = {
                key: self._allowance[key] for key in ("target", "basis_sha256")
            }
        self._phase("stage", "staged", **fields)
        self._count += 1
        self._bytes += len(part)
        self._digest.update(part)

    def append(self, frames):
        if self._failed:
            raise KernelWriteError(
                "This publication upload has failed",
                outcome_unknown=self.outcome_unknown,
            )
        pending, self._tail = self._tail, b""
        for part in capture_parts(chain((pending,), frames)):
            if len(part) == CAPTURE_PART_BYTES:
                self._stage(part)
            else:
                self._tail = part

    def seal(self, submission, *, fact_prefix=False):
        if self._tail:
            self._stage(self._tail)
            self._tail = b""
        self._phase(
            "seal",
            "sealed",
            submission=submission,
            **({"fact_prefix": True} if fact_prefix else {}),
            part_count=self._count,
            byte_count=self._bytes,
            stream_sha256=self._digest.hexdigest(),
        )

    def commit(self, *, rebuild_target=None):
        receipt = self._call("commit")
        if rebuild_target is not None:
            ids = receipt.get("result_ids")
            if (
                receipt.get("status") != "ready"
                or receipt.get("target") != rebuild_target
                or not isinstance(ids, dict)
                or any(not isinstance(new, str) for new in ids.values())
            ):
                self._failed = True
                self.outcome_unknown = True
                raise KernelWriteError("Invalid rebuild commit receipt")
        elif (
            receipt.get("generation") != self._generation
            or receipt.get("accepted") is not True
            or not isinstance(receipt.get("catalog_generation"), str)
            or type(receipt.get("atom_epoch")) is not int
        ):
            self._failed = True
            self.outcome_unknown = True
            raise KernelWriteError("Invalid publication commit receipt")
        return receipt

    def discard(self):
        self._phase("discard", "discarded")
