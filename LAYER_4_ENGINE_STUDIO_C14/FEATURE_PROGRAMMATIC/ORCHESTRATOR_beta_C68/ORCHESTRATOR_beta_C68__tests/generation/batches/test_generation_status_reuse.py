"""Keep Status domains pinned to the admitted generation after a rebuild."""

import unittest
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation__shared import (
    GenerationJobs,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.worker.checkpoint.checkpoint__shared import (
    ReuseRecord,
)


def _generation(binding, witness, domains, prior, admitted_base):
    jobs = GenerationJobs("test", binding, "/tmp/kernel.sock")
    jobs.startup_replay = False
    result = {"snapshot": {}, "reuse": witness.copy()}
    accepted = ReuseRecord(
        **witness,
        base_generation=admitted_base,
        status_domains=domains,
    )
    with (
        patch.object(
            jobs,
            "_capture_generation",
            return_value=(result, prior, {}),
        ),
        patch.object(
            jobs,
            "_admit_live_result",
            return_value={"generation": "new"},
        ),
        patch.object(jobs, "_accept_live_generation"),
        patch(
            "FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation.read_reuse",
            return_value=accepted,
        ),
    ):
        jobs._attempt_generation(None, prior)
    saved = jobs.generation_reuse.model_dump(exclude_unset=True)
    return saved


class GenerationStatusReuseTest(unittest.TestCase):
    def _assert_admitted_domains(self, saved, domains, admitted_base):
        self.assertEqual("new", saved["base_generation"])
        if admitted_base == "new":
            self.assertEqual(domains, saved["status_domains"])
        else:
            self.assertNotIn("status_domains", saved)

    def test_cold_and_rebuild_use_admitted_domains(self):
        binding = {
            "root": "/tmp",
            "control_root": "control",
            "manifest_path": "manifest.md",
            "manifest_sha256": "a" * 64,
            "project_prefix": "AN",
        }
        witness = {"inputs": {}, "graph_config": None, "endpoints": {}}
        domains = {
            "S": ["active"],
            "T": ["active", "triage"],
            "P": ["active"],
            "C": ["active"],
        }
        for prior in (
            None,
            witness
            | {
                "base_generation": "old",
                "status_domains": {
                    "S": ["active"],
                    "T": ["active"],
                    "P": ["active"],
                    "C": ["active"],
                },
            },
        ):
            for admitted_base in ("new", "stale"):
                with self.subTest(prior=prior, admitted_base=admitted_base):
                    saved = _generation(
                        binding, witness, domains, prior, admitted_base
                    )
                    self._assert_admitted_domains(
                        saved, domains, admitted_base
                    )

    def test_carrier_delta_retains_domains_without_reloading_checkpoint(self):
        binding = {
            "root": "/tmp",
            "control_root": "control",
            "manifest_path": "manifest.md",
            "manifest_sha256": "a" * 64,
            "project_prefix": "AN",
        }
        jobs = GenerationJobs("test", binding, "/tmp/kernel.sock")
        domains = {
            "S": ["active"],
            "T": ["active", "triage"],
            "P": ["active"],
            "C": ["active"],
        }
        prior = {
            "inputs": {},
            "graph_config": None,
            "endpoints": {},
            "base_generation": "old",
            "status_domains": domains,
        }
        result = {
            "base_generation": "old",
            "paths": [["control", "a.md"]],
            "snapshot": {"atoms": []},
        }
        with (
            patch.object(
                jobs, "_capture_generation", return_value=(result, prior, {})
            ),
            patch.object(
                jobs, "_admit_live_result", return_value={"generation": "new"}
            ),
            patch.object(jobs, "_accept_live_generation"),
            patch(
                "FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation.read_reuse"
            ) as read,
        ):
            jobs._attempt_generation(None, prior)
        read.assert_not_called()
        self.assertEqual(domains, jobs.generation_reuse.status_domains)
