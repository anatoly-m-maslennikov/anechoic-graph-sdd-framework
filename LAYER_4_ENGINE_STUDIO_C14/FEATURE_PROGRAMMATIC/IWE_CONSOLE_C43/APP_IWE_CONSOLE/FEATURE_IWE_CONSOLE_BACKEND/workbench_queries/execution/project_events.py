"""Forward queued Project notifications to their database owner."""

import logging
import threading


def relay_source_events(client, watcher, *, journal):
    stopped = threading.Event()

    def relay():
        while client.available and not stopped.is_set():
            batch = watcher.changes(timeout=0.1)
            if stopped.is_set():
                break
            if batch or journal:
                try:
                    client.write_request("source_events", batch)
                except Exception:
                    logging.getLogger(__name__).exception(
                        "Project source event relay stopped"
                    )
                    break

    thread = threading.Thread(
        target=relay, name="project-source-events", daemon=True
    )
    thread.start()
    return stopped, thread
