export type WorkspaceView = { id: string; sql: string; name?: string; revision:
  number; cursor_position: number; result?: { query_id?: string | null } };
export type WorkspaceState = { workspace_id: string;
  active_view_id: string; views: WorkspaceView[] };
