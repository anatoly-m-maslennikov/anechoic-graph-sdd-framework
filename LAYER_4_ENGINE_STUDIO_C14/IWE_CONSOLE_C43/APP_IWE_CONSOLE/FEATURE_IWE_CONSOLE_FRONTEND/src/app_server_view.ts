import type { Tab } from './app_actions';
import type { WorkspaceView } from './lib/lib__shared';

export function serverViewChanges(
  current: Tab, server: WorkspaceView, replace: boolean,
): Partial<Tab> {
  const name = { name: server.name };
  if (!replace && (current.syncDirty || current.dirty) &&
      server.sql !== current.sql) {
    return { ...name, run: server.result, serverSql: server.sql,
      serverRevision: server.revision };
  }
  return {
    ...name, revision: server.revision, run: server.result,
    ...(replace ? { sql: server.sql, savedSql: server.sql,
      cursor: server.cursor_position, dirty: false, syncDirty: false,
      conflict: false, result: undefined, check: undefined,
      serverSql: undefined, serverRevision: undefined } : {}),
  };
}
