export interface OperationCaller {
  call<T>(name: string, arguments_: Record<string, unknown>): Promise<T>;
}

export class WorkbenchRequestError extends Error {
  constructor(message: string, readonly code?: string) { super(message); }
}
