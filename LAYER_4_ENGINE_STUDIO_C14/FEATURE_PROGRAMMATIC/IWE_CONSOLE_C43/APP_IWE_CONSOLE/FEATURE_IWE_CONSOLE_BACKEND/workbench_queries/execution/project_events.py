"""Forward queued Project notifications to their database owner."""

import logging
import threading

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

_LOG = logging.getLogger(__name__)
_POLL_SECONDS = 0.1


def _send_events(client, stopped, batch):
    first_attempt = True
    while client.available and not stopped.is_set():
        try:
            client.write_request("source_events", batch)
            return
        except (OSError, WorkbenchUnavailableError) as error:
            if first_attempt:
                _LOG.warning(
                    "Project source event relay will retry: %s", error
                )
                first_attempt = False
            stopped.wait(_POLL_SECONDS)


def relay_source_events(client, watcher, *, journal):
    stopped = threading.Event()

    def relay():
        while client.available and not stopped.is_set():
            batch = watcher.changes(timeout=_POLL_SECONDS)
            if batch or journal:
                _send_events(client, stopped, batch)

    thread = threading.Thread(
        target=relay, name="project-source-events", daemon=True
    )
    thread.start()
    return stopped, thread
