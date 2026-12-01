"""Submit an authorized SQL batch to the Project Kernel."""

import json

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import post_json


class KernelWriteError(RuntimeError):
    pass


class KernelWrite:
    def __init__(self, socket_path, instance_id, *, write_grant, timeout=None):
        if not isinstance(write_grant, str) or not write_grant:
            raise ValueError("A write grant is required")
        self.socket_path = socket_path
        self.instance_id = instance_id
        self.write_grant = write_grant
        self.timeout = timeout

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

    def _write(self, payload):
        request = json.dumps(
            payload, ensure_ascii=False, allow_nan=False
        ).encode("utf-8")
        try:
            status, raw = post_json(
                self.socket_path,
                self.timeout,
                "/database/write",
                request,
                {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.write_grant}",
                },
            )
            result = json.loads(raw)
            if status != 200 or "error" in result:
                raise KernelWriteError(
                    str(
                        result.get("error", {}).get(
                            "message", "Kernel write failed"
                        )
                    )
                )
            value = result["result"]
            if not isinstance(value, dict):
                raise ValueError("Invalid result")
            return value
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise KernelWriteError(
                "Cannot write the admitted Project through the Kernel"
            ) from error


def stage_spec_batch(
    socket_path,
    instance_id,
    manifest_sha256,
    generation,
    operation,
    *,
    write_grant,
    timeout=None,
    **fields,
):
    """Submit a bounded write to the bound Beta Project's Spec staging scope."""
    try:
        return KernelWrite(
            socket_path, instance_id, write_grant=write_grant, timeout=timeout
        )._stage_spec(manifest_sha256, generation, operation, **fields)
    except KernelWriteError as error:
        raise ValueError(str(error)) from error
