import assert from 'node:assert/strict';
import test from 'node:test';
import { loadLib } from './vite/vite__shared.ts';

const { HttpOperationCaller, McpAppTransport, lifecycleResult } = await loadLib();
const instance = 'a'.repeat(64);
const project = { prefix: 'AN', instance_id: instance };

test('HTTP sends Tool names and optional Project roots to the REST API',
  async () => {
  const previous = globalThis.fetch;
  try {
    for (const root of [null, '', '/Project A']) {
      const args = { sql: 'SELECT 1' };
      const value = { query_id: 'first' };
      globalThis.fetch = async (url, request) => {
        assert.equal(url, '/');
        assert.equal(request?.method, 'POST');
        const headers = new Headers(request?.headers);
        assert.equal(headers.get('content-type'), 'application/json');
        assert.equal(headers.get('X-Anechoic-Project-Instance'), instance);
        assert.deepEqual(JSON.parse(String(request?.body)), {
          name: 'new_tool',
          arguments: root ? { ...args, project_root: root } : args,
          session_id: null,
          public_base_url: null,
        });
        return Response.json({ result: { value, text: 'Tool text' }, project });
      };
      const caller = new HttpOperationCaller(instance, root);
      assert.deepEqual(await caller.call('new_tool', args), value);
    }
  } finally { globalThis.fetch = previous; }
});

test('HTTP preserves partial saves and lifecycle failures inside Tool results',
  async () => {
  const previous = globalThis.fetch;
  try {
    const caller = new HttpOperationCaller(instance, null);
    const partial = { outcome: 'partial', save_error: 'save failed' };
    globalThis.fetch = async () => Response.json({
      result: { value: partial, text: null }, project,
    });
    assert.deepEqual(await caller.call('query_run', {}), partial);
    const blocked = { status: 'blocked', errors: [{
      code: 'source_changed', message: 'The source changed.',
    }] };
    globalThis.fetch = async () => Response.json({
      result: { value: blocked, text: null }, project,
    });
    const value = await caller.call('atom_lifecycle_update', {});
    assert.deepEqual(value, blocked);
    assert.throws(() => lifecycleResult(value), {
      message: 'The source changed.', code: 'source_changed',
    });
  } finally { globalThis.fetch = previous; }
});

test('HTTP preserves Tool and Project faults at either HTTP status',
  async () => {
  const previous = globalThis.fetch;
  try {
    const caller = new HttpOperationCaller(instance, null);
    for (const status of [200, 400]) {
      globalThis.fetch = async () => Response.json({ error: {
        message: 'bad SQL', code: 'query_error', scope: 'tool',
        tool_result: { outcome: 'failed', diagnostics: ['query_error: bad SQL'] },
      }, project }, { status });
      await assert.rejects(caller.call('query_run', {}), {
        message: 'bad SQL', code: 'query_error',
      });
    }
    globalThis.fetch = async () => Response.json({ error: {
      message: 'Select a Project.', code: 'missing_project_root',
      scope: 'project',
    }, project: null });
    await assert.rejects(caller.call('query_run', {}), {
      message: 'Select a Project.', code: 'missing_project_root',
    });
  } finally { globalThis.fetch = previous; }
});

test('HTTP rejects malformed responses',
  async () => {
  const previous = globalThis.fetch;
  try {
    const caller = new HttpOperationCaller(instance, null);
    globalThis.fetch = async () => assert.fail('Fetch without a Project instance');
    for (const invalid of [undefined, 'malformed']) {
      await assert.rejects(new HttpOperationCaller(invalid, null).call(
        'query_run', {}), /no valid Project instance/);
    }
    globalThis.fetch = async () => new Response(
      '<html>unavailable</html>', { status: 503 });
    await assert.rejects(caller.call('query_run', {}), /expected JSON/);
    globalThis.fetch = async () => new Response('[]');
    await assert.rejects(caller.call('query_run', {}), /expected an object/);
    globalThis.fetch = async () => Response.json({
      error: 'bad SQL', project: null,
    });
    await assert.rejects(caller.call('query_run', {}), /error response/);
    globalThis.fetch = async () => Response.json({
      result: { value: {}, text: false }, project,
    });
    await assert.rejects(caller.call('query_run', {}), /expected a Tool result/);
    for (const envelope of [
      { result: { value: {}, text: null } },
      { result: { value: {}, text: null }, project, extra: true },
      { error: { message: 'bad SQL', code: 'query_error', scope: 'tool',
        tool_result: null }, result: { value: {}, text: null }, project },
      { error: { message: 'bad SQL', code: 'query_error', scope: 'tool',
        tool_result: null }, project, extra: true },
    ]) {
      globalThis.fetch = async () => Response.json(envelope);
      await assert.rejects(caller.call('query_run', {}), /response envelope/);
    }
    for (const error of [
      { message: 'bad', code: 'bad', scope: 'tool' },
      { message: 'bad', code: 'bad', scope: 'project', extra: true },
      { message: 'bad', code: 'bad', scope: 'tool', tool_result: 'bad' },
    ]) {
      globalThis.fetch = async () => Response.json({ error, project: null });
      await assert.rejects(caller.call('query_run', {}), /error response/);
    }
  } finally { globalThis.fetch = previous; }
});

test('HTTP rejects missing, malformed, and mismatched Project receipts',
  async () => {
  const previous = globalThis.fetch;
  try {
    const caller = new HttpOperationCaller(instance, null);
    for (const receipt of [null, { instance_id: instance },
      { ...project, prefix: '' }, { ...project, extra: true },
      { ...project, instance_id: 'b'.repeat(64) }]) {
      globalThis.fetch = async () => Response.json({
        result: { value: {}, text: null }, project: receipt,
      });
      await assert.rejects(caller.call('query_run', {}), {
        code: 'project_receipt_mismatch',
      });
    }
  } finally { globalThis.fetch = previous; }
});

test('MCP preserves validated Tool diagnostics and codes', async () => {
  const previous = globalThis.window;
  let receive: (event: { source: object; data: unknown }) => void;
  let result: { isError: boolean;
    structuredContent: Record<string, unknown> } = {
    isError: true, structuredContent: { outcome:
      'failed', diagnostics: ['query_error: bad SQL'] },
  };
  const host = { postMessage(request: { id: number }) {
    receive({ source: host, data: { jsonrpc:
      '2.0', id: request.id, result } });
  } };
  globalThis.window = {
    parent: host, addEventListener: (_event: string,
      handler: typeof receive) => { receive = handler; },
  } as unknown as typeof window;
  try {
    const caller = new McpAppTransport(window.parent);
    caller['input'] = { sessionId: 'session', projectRoot: '/project' };
    await assert.rejects(caller.call('query_run', {}), {
      message: 'query_error: bad SQL', code: 'query_error' });
    result = { isError: true, structuredContent: {} };
    await assert.rejects(caller.call('query_run', {
      }), /Invalid Workbench tool error response/);
    result = { isError: false, structuredContent: {
      outcome: 'partial', save_error: 'save failed' } };
    assert.equal((await caller.call<{ save_error: string }>(
      'query_run', {})).save_error, 'save failed');
  } finally { globalThis.window = previous; }
});

test('HTTP query stream requires a complete terminal and keeps partial errors',
  async () => {
  const previous = globalThis.fetch;
  const caller = new HttpOperationCaller(instance, '/Project A');
  const columns = { type: 'columns', columns: [{ name: 't', type: 'TIMESTAMP_NS' }] };
  const row = { type: 'row', values: ['2025-01-02T03:04:05.123456789'] };
  const done = { type: 'done', row_count: 1 };
  const send = (frames: object[]) => new Response(
    frames.map((frame) => JSON.stringify(frame) + '\n').join(''),
    { headers: { 'content-type': 'application/x-ndjson' } },
  );
  try {
    globalThis.fetch = async (_url, request) => {
      assert.equal(new Headers(request?.headers).get('accept'), 'application/x-ndjson');
      assert.equal(JSON.parse(String(request?.body)).arguments.project_root, '/Project A');
      return send([columns, row, done]);
    };
    const received: unknown[] = [];
    await caller.stream('query_run', { sql: 'SELECT 1' }, (frame) => received.push(frame));
    assert.deepEqual(received, [columns, row, done]);
    globalThis.fetch = async () => send([columns, row]);
    const partial: unknown[] = [];
    await assert.rejects(caller.stream('query_run', {}, (frame) => partial.push(frame)),
      /without a terminal receipt/);
    assert.deepEqual(partial, [columns, row]);
    globalThis.fetch = async () => send([columns, row, {
      type: 'error', code: 'query_error', message: 'query failed',
    }]);
    await assert.rejects(caller.stream('query_run', {}, () => {}), {
      message: 'query failed', code: 'query_error',
    });
  } finally { globalThis.fetch = previous; }
});
