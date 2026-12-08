"""Check hidden failure candidates without guessing local API names."""

import ast
from textwrap import dedent
import unittest

from LAYER_1_TEST_GATES_C96.failure_delivery import (
    failure_delivery__shared as delivery,
)
from LAYER_1_TEST_GATES_C96.failure_paths import (
    hidden_failures__shared as gate,
)


class HiddenFailureTests(unittest.TestCase):
    def rules(self, source):
        return [
            rule
            for _, _, rule, _, priority in gate.source_findings(
                ast.parse(dedent(source))
            )
            if priority == "warning"
        ]

    def test_cleanup_evidence_keeps_unresolved_errors_visible(self):
        source = """\
            import asyncio as tasks
            import sys
            def report():
                try:
                    sys.stderr.write("failure")
                except Exception:
                    pass
            async def stop(pending, other):
                for task in pending:
                    if not task.done():
                        task.cancel()
                if pending:
                    await tasks.gather(*pending, return_exceptions=True)
                await tasks.gather(*other, return_exceptions=True)
            async def run(operation):
                try:
                    await tasks.shield(operation)
                except tasks.CancelledError:
                    await tasks.gather(operation, return_exceptions=True)
                    raise
        """
        findings = gate.source_findings(ast.parse(dedent(source)))
        self.assertEqual(
            [
                ("empty_handler", "review"),
                ("discarded_task_errors", "review"),
                ("discarded_task_errors", "warning"),
                ("discarded_task_errors", "review"),
            ],
            [(rule, priority) for _, _, rule, _, priority in findings],
        )

    def test_narrow_candidates_still_enter_review(self):
        findings = gate.source_findings(
            ast.parse(
                dedent("""\
            from contextlib import suppress
            def erase():
                with suppress(FileNotFoundError):
                    delete()
                try:
                    delete()
                except FileNotFoundError:
                    pass
                try:
                    return load()
                except OSError:
                    report()
                    return None
        """)
            )
        )
        self.assertEqual(
            ["review", "review", "review"],
            [priority for _, _, _, _, priority in findings],
        )

    def test_resolved_caller_tests_the_value_returned_on_error(self):
        files = {
            "capture.py": ast.parse(
                "def capture():\n    try:\n        fetch()\n"
                "    except OSError, RuntimeError:\n        return None\n"
            ),
            "caller.py": ast.parse(
                "from capture import capture as read\n\ndef run():\n"
                "    data = read()\n    if data is None:\n        return build()\n"
            ),
        }
        findings = [
            dict(
                path="capture.py",
                line=line,
                column=column,
                rule=rule,
                priority=priority,
            )
            for line, column, rule, _, priority in gate.source_findings(
                files["capture.py"]
            )
        ]

        def resolve(request):
            self.assertEqual(["caller.py", "capture.py"], request["paths"])
            return (
                [
                    (
                        "capture",
                        "module:capture.py",
                        "function",
                        "capture",
                        1,
                        0,
                    ),
                    ("run", "module:caller.py", "function", "run", 3, 0),
                ],
                [("run", "capture", 4, 11)],
            )

        targets = delivery.fallback_consumers.owners(
            files["capture.py"], findings
        )
        guards = delivery.fallback_consumers.sites(
            "caller.py", files["caller.py"]
        )
        delivery.fallback_consumers.attach(targets, guards, resolve)
        self.assertEqual("caller.py", findings[0]["consumers"][0]["path"])
        self.assertEqual(5, findings[0]["consumers"][0]["line"])

    def test_repeated_awaited_call(self):
        self.assertEqual(
            ["retry_after_exception"],
            self.rules("""\
                async def invoke():
                    try:
                        await write()
                    except OSError:
                        await write()
            """),
        )

    def test_transport_defaults_and_explicit_options(self):
        self.assertEqual(
            [
                "library_retry",
                "library_retry",
                "library_redirect",
                "library_retry",
            ],
            self.rules("""\
                from urllib3 import PoolManager as Pool
                import httpx2 as http
                from tenacity import retry as again
                Pool()
                Pool(retries=False)
                http.HTTPTransport()
                http.HTTPTransport(retries=2)
                http.Client(follow_redirects=True)
                @again
                def run():
                    pass
            """),
        )

    def test_shadowed_and_class_local_imports_do_not_leak(self):
        self.assertEqual(
            ["library_retry"],
            self.rules("""\
                from urllib3 import PoolManager as Pool
                def run(Pool):
                    Pool()
                class Service:
                    from urllib3 import PoolManager as Local
                    Local()
                    def open(self):
                        Local()
            """),
        )

    def test_discarded_async_and_process_errors(self):
        self.assertEqual(
            [
                "discarded_task_errors",
                "unobserved_task",
                "discarded_exit_status",
            ],
            self.rules("""\
                import asyncio as tasks
                from subprocess import run as launch
                async def perform():
                    await tasks.gather(send(), return_exceptions=True)
                    result = await tasks.gather(send(), return_exceptions=True)
                    await tasks.create_task(send())
                    tasks.create_task(send())
                    launch(["run"])
                    launch(["run"], check=True)
                    return result
            """),
        )

    def test_detects_fallback_retry_and_suppression(self):
        self.assertEqual(
            [
                "retry_after_exception",
                "fallback_after_exception",
                "exception_suppression",
                "empty_handler",
                "finally_masks_exception",
            ],
            self.rules("""\
                from contextlib import suppress as ignore
                from json import loads as decode
                def perform():
                    try:
                        return write()
                    except OSError:
                        return write()
                def read():
                    try:
                        return decode(raw)
                    except ValueError:
                        return []
                def cleanup():
                    with ignore(Exception):
                        close()
                    try:
                        open_file()
                    except OSError, RuntimeError:
                        pass
                    try:
                        open_file()
                    finally:
                        return None
            """),
        )

    def test_internal_loop_and_explicit_error_remain_distinct(self):
        self.assertEqual(
            ["exception_suppression"],
            self.rules("""\
                def publish():
                    try:
                        write()
                    finally:
                        for name in names:
                            break
                def handle():
                    try:
                        return write()
                    except OSError as error:
                        return result(errors=[error])
                class Manager:
                    def __exit__(self, kind, value, trace):
                        return True
            """),
        )

    def test_repeated_error_construction_and_empty_collection_differ(self):
        self.assertEqual(
            ["fallback_after_exception"],
            self.rules("""\
                import json
                def inspect():
                    try:
                        check()
                        return error("invalid")
                    except OSError:
                        return error("invalid")
                def parse():
                    try:
                        json.loads(raw)
                        return set()
                    except ValueError:
                        return set()
            """),
        )

    def test_precise_defaults_and_expected_control_flow(self):
        self.assertEqual(
            ["fallback_after_exception", "fallback_after_exception"],
            self.rules("""\
                from contextlib import suppress
                def close():
                    with suppress(FileNotFoundError):
                        remove()
                    try:
                        remove()
                    except FileNotFoundError:
                        pass
                def run():
                    try:
                        work()
                    except OSError:
                        print("failed")
                        return 1
                def number(value):
                    try:
                        return int(value)
                    except ValueError:
                        return 0
                def capture():
                    try:
                        read()
                    except OSError, UnsupportedDelta:
                        return None
            """),
        )
