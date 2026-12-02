"""Run a disposable two-Project shared MCP host proof on the source checkout."""
import asyncio
from contextlib import suppress
import json
from hashlib import sha256
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import ProxyHandler, build_opener

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.FEATURE_MCP__tests.runtime.core.group_2.example_project import project

ROOT = Path(__file__).resolve().parents[5]
ENGINE = ROOT / 'LAYER_4_ENGINE_STUDIO_C14'


def fixture(root, unique):
    task = project(root)
    ontology = root / '_anechoic_example/LAYER_1_META_ONTOLOGY_C9'
    shutil.copytree(ROOT / 'LAYER_1_META_ONTOLOGY_C9', ontology)
    for carrier in sorted(ontology.rglob('*.md')):
        carrier.write_text(carrier.read_text().replace('AN-S-', 'EX-S-'))
        if carrier.name.startswith('AN-S-'):
            carrier.rename(carrier.with_name('EX-S-' + carrier.name[5:]))
    text = task.read_text().replace('EX-T-1', f'EX-T-{unique}')
    task.rename(task.with_name(f'EX-T-{unique}-TASK--example.md')).write_text(text)
    return task.parent


async def exercise(endpoint, roots, folders, log):
    import httpx2
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client
    async with httpx2.AsyncClient(trust_env=False, timeout=120) as http:
        async with streamable_http_client(endpoint + '/anechoic/mcp', http_client=http) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                tools = (await session.list_tools()).tools
                tool = next(t for t in tools if t.name == 'query_run')
                assert 'project_root' in tool.input_schema['required']
                async def query(root):
                    result = await session.call_tool('query_run', {
                        'project_root': str(root), 'sql': "SELECT reference FROM atoms WHERE reference LIKE 'EX-T-%' ORDER BY reference",
                        'result_delivery': 'inline', 'result_format': 'json_matrix'})
                    assert not result.is_error, result.structured_content
                    return result.structured_content['rows']
                async def wait_rows(root, expected):
                    deadline = time.monotonic() + 90
                    while time.monotonic() < deadline:
                        rows = await query(root)
                        if rows == expected:
                            return rows
                        await asyncio.sleep(.5)
                    raise AssertionError((str(root), expected, rows))
                alpha = [['EX-T-11']]
                beta = [['EX-T-22']]
                await wait_rows(roots[0], alpha)
                await wait_rows(roots[1], beta)
                async def rest_query(root):
                    response = await http.post(endpoint + '/', json={'name': 'query_run', 'arguments': {'project_root': str(root), 'sql': "SELECT reference FROM atoms WHERE reference LIKE 'EX-T-%' ORDER BY reference", 'result_delivery': 'inline', 'result_format': 'json_matrix'}, 'session_id': None, 'public_base_url': None})
                    assert response.status_code == 200, response.text
                    value = response.json()
                    assert 'result' in value, value
                    return value['result']['value']['rows']
                assert await rest_query(roots[0]) == alpha
                assert await rest_query(roots[1]) == beta
                watcher = Path(os.environ['ANECHOIC_ATOM_WATCHER']).resolve(strict=True)
                records = [json.loads(line.split('ANECHOIC_STARTUP_TIMING ', 1)[1])
                           for line in log.read_text().splitlines()
                           if 'ANECHOIC_STARTUP_TIMING ' in line]
                watcher_pids = {row['pid'] for row in records
                                if row.get('phase') == 'atom_watcher_ready'
                                and row.get('loader') == 'rust'}
                assert len(watcher_pids) >= 2, records
                outside = await session.call_tool('query_run', {'project_root': str(roots[0].parent.parent), 'sql': 'SELECT 1'})
                assert outside.is_error, outside.structured_content
                refusal = await http.post(endpoint + '/', json={'name': 'query_run', 'arguments': {'project_root': str(roots[0].parent.parent), 'sql': 'SELECT 1'}, 'session_id': None, 'public_base_url': None})
                assert 'error' in refusal.json(), refusal.text
                invalid = await http.post(endpoint + '/', json={'name': 'query_run', 'arguments': {'project_root': str(roots[0]), 'sql': 1}, 'session_id': None, 'public_base_url': None})
                assert 'error' in invalid.json(), invalid.text
                source = folders[0] / 'EX-T-11-TASK--example.md'
                new = folders[0] / 'EX-T-33-TASK--watcher.md'
                new.write_text(source.read_text().replace('EX-T-11', 'EX-T-33'))
                await wait_rows(roots[0], alpha + [['EX-T-33']])
                assert await query(roots[1]) == beta
                assert await rest_query(roots[0]) == alpha + [['EX-T-33']]
                assert await rest_query(roots[1]) == beta
                new.unlink()
                await wait_rows(roots[0], alpha)
                assert await query(roots[1]) == beta
                assert await rest_query(roots[0]) == alpha
                assert await rest_query(roots[1]) == beta
                print(json.dumps({'selection': 'passed', 'rest_and_mcp_query_parity': 'passed', 'rest_and_mcp_outside_refusal': 'passed', 'rest_invalid_argument_refusal': 'passed', 'sql_isolation': 'passed', 'watcher_create_delete': 'passed', 'watcher_sha256': sha256(watcher.read_bytes()).hexdigest(), 'rust_watcher_pids': sorted(watcher_pids)}), flush=True)


def main():
    with tempfile.TemporaryDirectory(prefix='an4189-shared-host-') as temporary:
        base = Path(temporary).resolve()
        projects = base / 'projects'
        roots = [projects / 'alpha', projects / 'beta']
        folders = [fixture(root, number) for root, number in zip(roots, (11, 22), strict=True)]
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            port = sock.getsockname()[1]
        settings = base / 'host.toml'
        settings.write_text(f'schema_version=1\n[shared_mcp]\nprojects_root={str(projects)!r}\nhttp_port={port}\nmax_loaded_projects=2\n[project_defaults]\nworkbench_storage="memory"\njournal_storage="files"\n')
        command = [sys.executable, '-B', '-m', 'FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime', '--host-settings', str(settings), '--host', '127.0.0.1', '--port', str(port)]
        env = os.environ | {'PYTHONPATH': str(ENGINE), 'ANECHOIC_RUNTIME_PROFILE': 'host-test', 'ANECHOIC_ATOM_INGEST': 'python', 'PYTHONDONTWRITEBYTECODE': '1', 'ANECHOIC_STARTUP_TIMING': '1'}
        endpoint = f'http://127.0.0.1:{port}'
        log = base / 'host.log'
        with log.open('w+') as stream:
            process = subprocess.Popen(command, cwd=ENGINE, env=env, stdout=stream, stderr=stream, start_new_session=True)
            try:
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline and process.poll() is None:
                    try:
                        with build_opener(ProxyHandler({})).open(endpoint + '/anechoic/health', timeout=2) as response:
                            if json.load(response)['state'] == 'ready':
                                break
                    except (OSError, ValueError):
                        pass
                    time.sleep(.2)
                else:
                    raise RuntimeError('Shared host did not become ready')
                asyncio.run(exercise(endpoint, roots, folders, log))
            except BaseException:
                stream.flush()
                print(log.read_text(), file=sys.stderr)
                raise
            finally:
                if process.poll() is None:
                    process.terminate()
                    with suppress(subprocess.TimeoutExpired):
                        process.wait(timeout=20)
                    if process.poll() is None:
                        process.kill()
                        process.wait()


if __name__ == '__main__':
    main()
