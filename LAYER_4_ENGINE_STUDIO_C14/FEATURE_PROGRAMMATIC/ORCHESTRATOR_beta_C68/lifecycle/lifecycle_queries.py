"""Read the exact Atom document from the private database."""

from contextlib import closing
import json

from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.jobs import UnixConnection


def _query_rows(socket_path, instance_id, sql, purpose):
    request = json.dumps({"instance_id": instance_id, "sql": sql})
    with closing(UnixConnection(socket_path)) as connection:
        connection.request(
            "POST", "/database", request, {"Content-Type": "application/json"}
        )
        response = connection.getresponse()
        payload = json.loads(response.read())
        if response.status != 200:
            message = payload.get("error", {}).get("message", "query failed")
            raise ValueError(
                f"Kernel refused {purpose}: {str(message)[:1024]}"
            )
        return payload["result"]["rows"]
