export type QueryStreamFrame =
  | { type: 'columns'; columns: Array<{ name: string; type: string }> }
  | { type: 'row'; values: unknown[] }
  | { type: 'done'; row_count: number };

export interface OperationCaller {
  call<T>(name: string, arguments_: Record<string, unknown>): Promise<T>;
  stream?(name: string, arguments_: Record<string, unknown>,
    receive: (frame: QueryStreamFrame) => void,
    signal?: AbortSignal): Promise<void>;
}

export class WorkbenchRequestError extends Error {
  constructor(message: string, readonly code?: string) { super(message); }
}

type Artifact = { ref_id?: string; updated_at?: string; version?: number };
export type LifecycleResult = { artifact?: Artifact; savedDraft?: Artifact;
  publicationPending?: boolean };

function record(value: unknown): Record<string, unknown> {
  return value && typeof value === 'object' && !Array.isArray(
    value) ? value as Record<string, unknown> : {};
}

function artifact(value: unknown): Artifact | undefined {
  const item = record(value);
  if (typeof item.ref_id !== 'string' &&
    typeof item.updated_at !== 'string') return undefined;
  return { ...(typeof item.ref_id === 'string' ? { ref_id: item.ref_id } : {}),
    ...(typeof item.updated_at === 'string' ?
      { updated_at: item.updated_at } : {}),
    ...(typeof item.version === 'number' ? { version: item.version } : {}) };
}

export function lifecycleResult(value: unknown): LifecycleResult {
  if (!value || typeof value !== 'object' || Array.isArray(
    value)) throw new Error('Empty lifecycle response');
  const result = record(value);
  if (result.status === 'failed' ||
    result.status === 'blocked' || result.isError === true) {
    const details = Array.isArray(result.errors) ?
      result.errors.map(record) : [];
    const errors = details.map((error) => {
      return typeof error.message === 'string' ? error.message :
        typeof error.code === 'string' ? error.code : '';
    }).filter(Boolean).join('; ');
    const code = details.find((error) =>
      error.code === 'source_changed')?.code ?? details[0]?.code;
    throw new WorkbenchRequestError(errors || 'Lifecycle request failed',
      typeof code === 'string' ? code : undefined);
  }
  return { artifact: artifact(result.artifact),
    savedDraft: artifact(result.savedDraft),
    ...(record(result.publication).state === 'pending' ?
      { publicationPending: true } : {}) };
}

export function artifactRef(result: LifecycleResult): string {
  const item = result.savedDraft || result.artifact;
  if (!item?.ref_id) throw new Error(
    'Lifecycle response has no Atom reference');
  return item.ref_id;
}
