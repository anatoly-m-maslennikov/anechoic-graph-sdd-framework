import { TOOL_REST_PATH } from './query_run.generated';

import { WorkbenchRequestError, type OperationCaller,
  type QueryStreamFrame } from './request_contract';
export { WorkbenchRequestError, type OperationCaller } from './request_contract';

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function validFault(error: unknown): error is {
  message: string;
  code: string;
  tool_result?: unknown;
} {
  return isRecord(error) && typeof error.message === 'string' &&
    typeof error.code === 'string' && (error.scope === 'project' ?
      Object.keys(error).length === 3 : error.scope === 'tool' &&
      Object.keys(error).length === 4 && 'tool_result' in error &&
      (error.tool_result === null || isRecord(error.tool_result)));
}

function validReceipt(project: unknown, instance: string): boolean {
  return isRecord(project) && Object.keys(project).length === 2 &&
    typeof project.prefix === 'string' && !!project.prefix &&
    project.instance_id === instance;
}

async function readToolResult<T>(response: Response, instance: string) {
  let envelope: unknown;
  try { envelope = await response.json(); }
  catch { throw new Error('Invalid Workbench response: expected JSON.'); }
  if (!isRecord(envelope)) throw new Error(
    'Invalid Workbench response: expected an object.');
  const { error, result, project } = envelope;
  if (Object.keys(envelope).length !== 2 || !('project' in envelope) ||
      ('error' in envelope) === ('result' in envelope)) {
    throw new Error('Invalid Workbench response envelope.');
  }
  if (project === null ? 'result' in envelope : !validReceipt(project, instance)) {
    throw new WorkbenchRequestError(
      'The API receipt does not identify the selected Project.',
      'project_receipt_mismatch');
  }
  if (!response.ok || 'error' in envelope) {
    if (!validFault(error)) {
      throw new Error('Invalid Workbench error response.');
    }
    throw toolFailure(error.tool_result, error.message, error.code);
  }
  if (!isRecord(result) || Object.keys(result).length !== 2 ||
      !isRecord(result.value) ||
      (result.text !== null && typeof result.text !== 'string')) {
    throw new Error('Invalid Workbench response: expected a Tool result.');
  }
  return result.value as T;
}

export function toolFailure(value: unknown, message?
  : string, code?: string): WorkbenchRequestError {
  const result = isRecord(value) ? value : {};
  const diagnostics = (result.outcome === 'failed' ||
    result.outcome === 'rejected')
    && Array.isArray(result.diagnostics) && result.diagnostics.every(
      (item: unknown) => typeof item === 'string')
    ? result.diagnostics as string[] : [];
  const diagnostic = diagnostics.find((item) => item.length > 0);
  const diagnosticCode = diagnostic?.match(/^([a-z][a-z0-9_]*)(?:: |$)/)?.[1];
  return new WorkbenchRequestError(message || diagnostic ||
    'Invalid Workbench tool error response.', code || diagnosticCode);
}

export class HttpOperationCaller implements OperationCaller {
  constructor(private readonly projectInstance: string | undefined,
    private readonly projectRoot: string | null) {}

  async stream(name: string, arguments_: Record<string, unknown>,
    receive: (frame: QueryStreamFrame) => void,
    signal?: AbortSignal): Promise<void> {
    if (name !== 'query_run' || !this.projectInstance ||
        !/^[0-9a-f]{64}$/.test(this.projectInstance)) {
      throw new Error('The Console page has no valid query binding.');
    }
    const response = await fetch(TOOL_REST_PATH, {
      method: 'POST', signal,
      headers: { 'content-type': 'application/json',
        accept: 'application/x-ndjson',
        'X-Anechoic-Project-Instance': this.projectInstance },
      body: JSON.stringify({ name,
        arguments: this.projectRoot ?
          { ...arguments_, project_root: this.projectRoot } : arguments_,
        session_id: null, public_base_url: null }),
    });
    if (!response.ok || response.headers.get('content-type')?.split(';')[0] !==
        'application/x-ndjson' || !response.body) {
      throw new Error('The query stream was refused.');
    }
    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8', { fatal: true });
    let buffer = '', state = 'start', width = 0, rows = 0;
    let terminal: QueryStreamFrame | undefined;
    try {
      while (true) {
        const part = await reader.read();
        buffer += decoder.decode(part.value, { stream: !part.done });
        let newline = buffer.indexOf('\n');
        while (newline >= 0) {
          const line = buffer.slice(0, newline);
          buffer = buffer.slice(newline + 1);
          if (line.length > 8 * 1024 * 1024) throw new Error('Query frame too large.');
          const frame: unknown = JSON.parse(line);
          if (!isRecord(frame)) throw new Error('Invalid query frame.');
          if (state === 'start' && frame.type === 'columns' &&
              Array.isArray(frame.columns) && frame.columns.every((column) =>
                isRecord(column) && typeof column.name === 'string' &&
                typeof column.type === 'string')) {
            width = frame.columns.length; state = 'rows';
            receive(frame as QueryStreamFrame);
          } else if (state === 'rows' && frame.type === 'row' &&
              Array.isArray(frame.values) && frame.values.length === width) {
            rows++; receive(frame as QueryStreamFrame);
          } else if (state === 'rows' && frame.type === 'done' &&
              Number.isSafeInteger(frame.row_count) && frame.row_count === rows) {
            terminal = frame as QueryStreamFrame; state = 'done';
          } else if ((state === 'start' || state === 'rows') &&
              frame.type === 'error' && typeof frame.message === 'string' &&
              typeof frame.code === 'string') {
            throw new WorkbenchRequestError(frame.message, frame.code);
          } else throw new Error('Invalid query stream sequence.');
          newline = buffer.indexOf('\n');
        }
        if (buffer.length > 8 * 1024 * 1024) throw new Error('Query frame too large.');
        if (part.done) break;
      }
      if (buffer || state !== 'done' || !terminal) {
        throw new Error('The query stream ended without a terminal receipt.');
      }
      receive(terminal);
    } finally {
      await reader.cancel().catch(() => undefined);
      reader.releaseLock();
    }
  }

  async call<T>(name: string, arguments_: Record<string, unknown>): Promise<T> {
    if (!this.projectInstance || !/^[0-9a-f]{64}$/.test(this.projectInstance)) {
      throw new Error('The Console page has no valid Project instance.');
    }
    const response = await fetch(TOOL_REST_PATH, {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        'X-Anechoic-Project-Instance': this.projectInstance,
      },
      body: JSON.stringify({
        name,
        arguments: this.projectRoot ?
          { ...arguments_, project_root: this.projectRoot } : arguments_,
        session_id: null,
        public_base_url: null,
      }),
    });
    return readToolResult<T>(response, this.projectInstance);
  }
}
