"""Exercise deferred Graph analysis after the released formal receipt."""

import time

from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import KernelRead
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client,
)
from test_an_t_4185_baseline import accepted, project  # noqa: F401
from test_an_t_4185_binding import (
    test_graph_enabled_kernel_recovers_lost_formal_reply as _lost_reply_case,
)


def test_formal_receipt_schedules_analysis_for_committed_graph(
    project, accepted, monkeypatch
):
    (project.root / "analysis_probe.py").write_text(
        "def run(callback):\n    callback()\n"
    )
    original = kernel_client.KernelClient.publish_formal_rebuild
    observed = []

    def publish(client, job, binding, model, **kwargs):
        assert kwargs["graph"]["defer_analysis"] is True
        receipt = original(client, job, binding, model, **kwargs)
        reader = KernelRead(client.database_socket, binding.selection.instance_id)
        deadline = time.monotonic() + 45
        findings = []
        while time.monotonic() < deadline:
            ready = reader.select(
                "SELECT count(*) FROM information_schema.tables "
                "WHERE table_schema = 'main' AND table_name = 'state_effect_findings'"
            )
            if ready == [[1]]:
                findings = reader.select(
                    "SELECT status FROM main.state_effect_findings "
                    "WHERE relative_path = 'analysis_probe.py'"
                )
                if findings:
                    break
            time.sleep(0.1)
        assert findings
        committed = reader.select(
            "SELECT instance_id, catalog_generation FROM int.formal_committed_basis"
        )
        assert committed == [[receipt["instance_id"], receipt["catalog_generation"]]]
        observed.append(receipt)
        return receipt

    monkeypatch.setattr(kernel_client.KernelClient, "publish_formal_rebuild", publish)
    _lost_reply_case(project, accepted, monkeypatch, False)
    assert len(observed) == 1
