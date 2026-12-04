"""Pin admitted query generations while requests and Results use them."""

import anyio

from contextlib import contextmanager
from threading import RLock

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
    open_read,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    QueryExecutionError,
    WorkbenchUnavailableError,
)

from ._selected_workbench import (
    query_generation_astream,
    query_generation_operation,
)


class GenerationRouter:
    """Route new work to the active generation and Page to its Run owner."""

    def __init__(self, scope):
        self._scope = scope
        self._lock = RLock()
        self._active = None
        self._generations = []
        self._results = {}
        self._leases = {}
        self._unknown = set()

    def activate(self, generation):
        """Install a previously admitted, live generation without stopping old work."""
        if (
            generation.scope != self._scope
            or generation.process.poll() is not None
        ):
            raise WorkbenchUnavailableError(
                "Generation binding or process changed"
            )
        with self._lock:
            if any(item is generation for item in self._generations):
                raise ValueError("Generation was already admitted")
            self._generations.append(generation)
            self._leases[generation] = 0
            self._active = generation

    @staticmethod
    def _validate_operation(operation, args, kwargs):
        if operation not in {"check", "run", "page"}:
            raise ValueError("Unknown query operation")
        if not isinstance(args, (list, tuple)) or not isinstance(kwargs, dict):
            raise TypeError("Invalid query arguments")
        if operation == "run" and (
            kwargs.get("save", False) is not False or "name" in kwargs
        ):
            raise ValueError("Save must be handled by the Workbench owner")

    def _lease_operation(self, operation, args, kwargs):
        with self._lock:
            if operation == "page":
                query_id = args[0] if args else kwargs.get("query_id")
                if not isinstance(query_id, str) or not query_id:
                    raise ValueError("Invalid Result identity")
                generation = self._results.get(query_id)
                if generation is None:
                    raise ValueError("unknown query_id")
            else:
                generation = self._active
            if generation is None:
                raise WorkbenchUnavailableError(
                    "Query generation is unavailable"
                )
            if generation in self._unknown:
                raise WorkbenchUnavailableError(
                    "Query generation outcome is unknown"
                )
            self._leases[generation] += 1
            return generation

    def operation(self, operation, args, kwargs):
        self._validate_operation(operation, args, kwargs)
        generation = self._lease_operation(operation, args, kwargs)
        try:
            value = query_generation_operation(
                generation, generation.credential, operation, args, kwargs
            )
            if operation == "run":
                query_id = value.get("query_id")
                if not isinstance(query_id, str) or not query_id:
                    with self._lock:
                        self._unknown.add(generation)
                    raise WorkbenchUnavailableError(
                        "Run Result identity is unavailable"
                    )
                with self._lock:
                    if query_id in self._results:
                        self._unknown.add(generation)
                        raise WorkbenchUnavailableError(
                            "Run Result identity conflicts"
                        )
                    self._results[query_id] = generation
            return value
        except WorkbenchUnavailableError:
            with self._lock:
                self._unknown.add(generation)
            raise
        finally:
            with self._lock:
                self._leases[generation] -= 1

    async def astream(self, sql, options):
        """Keep the admitted generation leased until its stream is closed."""
        self._validate_operation("run", [sql], options)
        generation = self._lease_operation("run", [sql], options)
        source = query_generation_astream(
            generation, generation.credential, sql, options
        )
        settled = False
        try:
            async for frame in source:
                if frame.get("type") == "done":
                    settled = True
                yield frame
        except QueryExecutionError, ValueError:
            # These are received terminal refusals, not lost transport.
            settled = True
            raise
        finally:
            try:
                with anyio.CancelScope(shield=True):
                    await source.aclose()
            finally:
                with self._lock:
                    if not settled:
                        self._unknown.add(generation)
                    self._leases[generation] -= 1

    @contextmanager
    def active_lease(self):
        """Keep a catalog generation alive for one admitted lifecycle call."""
        with self._lock:
            generation = self._active
            if generation is None or generation in self._unknown:
                raise WorkbenchUnavailableError(
                    "Query generation is unavailable"
                )
            self._leases[generation] += 1
        try:
            yield generation
        finally:
            with self._lock:
                self._leases[generation] -= 1

    def result_control(self, query_id, operation):
        """Apply one owner-selected lifecycle change to its exact Result."""
        if operation not in {"pin", "unpin", "drop"}:
            raise ValueError("Invalid Result control")
        with self._lock:
            generation = self._results.get(query_id)
            if generation is None:
                raise ValueError("Unknown Result identity")
            if generation in self._unknown:
                raise WorkbenchUnavailableError("Result outcome is unknown")
            self._leases[generation] += 1
        try:
            reader = open_read(
                generation.socket,
                generation.instance,
                credential=generation.credential,
            )
            receipt = reader.operation(operation, [query_id], {})
            if receipt != {"changed": True}:
                raise WorkbenchUnavailableError(
                    "Result control outcome is unknown"
                )
            if operation == "drop":
                with self._lock:
                    del self._results[query_id]
        except KernelReadError as error:
            if error.code == "value_error":
                raise ValueError(str(error)) from error
            with self._lock:
                self._unknown.add(generation)
            raise WorkbenchUnavailableError(
                "Result control outcome is unknown"
            ) from error
        except WorkbenchUnavailableError:
            with self._lock:
                self._unknown.add(generation)
            raise
        finally:
            with self._lock:
                self._leases[generation] -= 1

    def release_result(self, query_id):
        self.result_control(query_id, "drop")

    def retired(self):
        """Return generations with no active request, Result or unknown outcome."""
        with self._lock:
            pinned = set(self._results.values()) | self._unknown
            return tuple(
                generation
                for generation in self._generations
                if generation is not self._active
                and self._leases[generation] == 0
                and generation not in pinned
            )

    def take_retired(self):
        """Fence and remove generations without a request, Result or unknown."""
        with self._lock:
            retired = self.retired()
            for generation in retired:
                self._generations.remove(generation)
                del self._leases[generation]
            return retired
