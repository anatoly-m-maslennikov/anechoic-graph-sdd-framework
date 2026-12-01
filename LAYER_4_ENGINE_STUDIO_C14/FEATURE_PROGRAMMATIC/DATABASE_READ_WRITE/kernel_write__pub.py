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

    def execute(self, statements):
        request = json.dumps(
            {"instance_id": self.instance_id, "statements": statements}
        )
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
            executed = result["result"]["executed"]
            if type(executed) is not int or executed != len(statements):
                raise KernelWriteError("Kernel returned invalid write count")
            return executed
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise KernelWriteError(
                "Cannot write the admitted Project through the Kernel"
            ) from error
