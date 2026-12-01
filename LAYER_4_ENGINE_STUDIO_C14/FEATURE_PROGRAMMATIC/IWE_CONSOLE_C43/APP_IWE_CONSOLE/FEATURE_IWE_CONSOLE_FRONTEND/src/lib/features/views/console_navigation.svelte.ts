import type { AtomDestination, AtomDocumentData } from '../console_document';
import { WorkbenchRequestError, type OperationCaller } from '../../request_contract';
import { artifactRef, type LifecycleResult } from '../../request_contract';

type Publication = { ref: string; status: string; version?: number };

export class ConsoleNavigation {
  modal = $state<string | null>(null);
  panes = $state<Record<string, string[]>>({});
  generation = $state(0);
  private publication?: Publication;
  private editors = new Map<() => Promise<boolean>, () => boolean>();

  constructor(private caller: OperationCaller, private tab: () => string,
    private openTab: (ref: string) => Promise<void>,
      private showPane: () => void) {}

  register = (flush: () => Promise<boolean>, dirty: () => boolean) => {
    this.editors.set(flush, dirty);
    return () => { this.editors.delete(flush); };
  };

  hasChanges() { return [...this.editors.values()].some((dirty) => dirty()); }

  async canNavigate() {
    for (const [flush, dirty] of this.editors) if (
      dirty() && !await flush()) return false;
    return true;
  }

  call = (name: string, args: Record<string,
    unknown>) => this.caller.call(name, args);
  private read = (ref: string) => this.caller.call<AtomDocumentData>(
    'iwe_console_atom_document', { ref_id: ref });

  load = async (ref: string) => {
    const expected = this.publication;
    if (!expected || this.modal !== ref || (expected.ref !== ref &&
      !(expected.status === 'draft' && expected.ref.startsWith(ref + '@')))) {
      return this.read(ref);
    }
    const document = await this.readPublished(expected, ref);
    if (this.publication === expected) this.publication = undefined;
    return expected.ref === ref ? document : this.read(ref);
  };

  private async readPublished(expected: Publication, visibleRef: string) {
    while (this.publication === expected && this.modal === visibleRef) {
      try {
        const document = await this.read(expected.ref);
        const reference = expected.ref.includes('@') ?
          document.exact_ref : document.ref_id;
        if (reference === expected.ref && document.status.toLowerCase() === expected.status &&
          (expected.version === undefined || Number(document.version) ===
            expected.version)) return document;
      } catch (error) {
        if (!(error instanceof WorkbenchRequestError) ||
          !['atom_not_found', 'workbench_unavailable'].includes(error.code ?? '')) {
          throw error;
        }
      }
      await new Promise<void>((resolve) => setTimeout(resolve, 100));
    }
    if (this.modal === visibleRef) return this.read(expected.ref);
    throw new Error('The document view closed before publication.');
  }

  dismiss = async () => { if (await this.canNavigate()) this.modal = null; };
  closePane = async () => { if (await this.canNavigate(
    )) this.panes = { ...this.panes, [this.tab()]: [] }; };

  open = async (ref: string, destination: AtomDestination) => {
    if (!await this.canNavigate()) return;
    if (destination === 'modal') { this.modal = ref; return; }
    if (destination === 'pane') {
      const tab = this.tab();
      this.panes = { ...this.panes, [tab]: [...new Set(
        [...(this.panes[tab] ?? []), ref])] };
      this.modal = null;
      this.showPane();
    } else await this.openTab(ref);
  };

  changed = async (result: LifecycleResult, status: string) => {
    if (!await this.canNavigate()) return;
    const ref = artifactRef(result);
    this.publication = result.publicationPending ?
      { ref, status, version: (result.savedDraft ?? result.artifact)?.version } : undefined;
    this.generation += 1;
    this.modal = ref;
  };
}
