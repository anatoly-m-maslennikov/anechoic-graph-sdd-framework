"""Exercise the failure paths missed in the source review."""

import ast
from textwrap import dedent

from LAYER_1_TEST_GATES_C96.failure_paths import (
    hidden_failures__shared as gate,
)


def findings(source):
    return [
        (rule, priority)
        for _, _, rule, _, priority in gate.source_findings(
            ast.parse(dedent(source))
        )
    ]


def test_detects_retry_with_changed_options_or_tuple_return():
    assert (
        findings("""
        def capture(target):
            try:
                return read(target, previous=True), target
            except BasisChanged:
                revalidate(target)
                return read(target), target

        def generation(target, reconcile):
            try:
                if reconcile:
                    return publish(target, strict=True)
                return publish(target)
            except PatchRejected:
                witness = read_witness()
                return publish(target, witness)
    """)
        == [("retry_after_exception", "warning")] * 2
    )


def test_different_call_target_and_shutdown_wait_stay_separate():
    assert (
        findings("""
        def capture(target, other):
            try:
                return read(target, previous=True), target
            except BasisChanged:
                return read(other), other

        def close(process):
            try:
                process.wait(timeout=delay)
            except TimeoutExpired:
                process.kill()
                process.wait()
    """)
        == []
    )


def test_skipped_compile_failure_requires_builtin_and_silent_continue():
    assert findings("""
        import builtins as python

        def capture(sources):
            for source in sources:
                try:
                    python.compile(source, '<input>', 'exec')
                except SyntaxError:
                    continue

        def validate(sources):
            for source in sources:
                try:
                    compile(source, '<input>', 'exec')
                except SyntaxError as error:
                    report(error)
                    continue

        def compile_examples(sources, compile):
            for source in sources:
                try:
                    compile(source)
                except LookupError:
                    continue
    """) == [("skipped_compilation_failure", "warning")]


def test_interruption_checks_failed_envelope_for_reported_effects():
    assert findings("""
        def release():
            try:
                with redirect():
                    result = launch()
            except KeyboardInterrupt:
                result = {'outcome': 'failed', 'error': 'interrupted'}
            return result

        def release_with_effects():
            try:
                return launch()
            except KeyboardInterrupt:
                return {'outcome': 'failed', 'effects': 'unknown'}
    """) == [("interrupted_effects", "review")]
