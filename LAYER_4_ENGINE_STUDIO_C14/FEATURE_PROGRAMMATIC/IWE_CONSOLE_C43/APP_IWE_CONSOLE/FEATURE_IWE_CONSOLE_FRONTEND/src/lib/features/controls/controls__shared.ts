export { default as Preferences } from './Preferences.svelte';
export { default as ViewTabs } from './ViewTabs.svelte';
export { default as SavedPanel } from './SavedPanel.svelte';
export { default as OpenSavedDialog } from './OpenSavedDialog.svelte';
export { default as NameDialog } from './NameDialog.svelte';
export { default as CommandPalette } from './CommandPalette.svelte';
export { default as Button } from './Button.svelte';
export { default as SyncStatus } from './SyncStatus.svelte';
export { default as SqlBuilder } from './SqlBuilder.svelte';
export type Command = { id: string; label: string; shortcut?:
  string; enabled: boolean; run: () => void };
export type PreferenceCommand = { id: string; label: string; run: () => void };
