import { readFileSync } from 'node:fs';

import { parse } from 'svelte/compiler';

const labels = new Set(['aria-label', 'aria-description',
  'title', 'alt', 'placeholder']);

function prose(source: string): string {
  const parts: string[] = [];
  const tree = parse(source, { modern: true });

  function visit(value: unknown): void {
    if (!value || typeof value !== 'object') return;
    if (Array.isArray(value)) {
      value.forEach(visit);
      return;
    }
    const node = value as Record<string, unknown>;
    if (node.type === 'Attribute') {
      if (typeof node.name === 'string' && labels.has(node.name)) {
        visit(node.value);
      }
      return;
    }
    if (node.type === 'Text' && typeof node.data === 'string') {
      if (node.data.trim()) parts.push(node.data);
      return;
    }
    for (const field of ['nodes', 'attributes', 'fragment',
      'consequent', 'alternate', 'body', 'fallback',
      'pending', 'then', 'catch']) {
      visit(node[field]);
    }
  }

  visit(tree.fragment);
  return parts.join('\n\n');
}

const sources = JSON.parse(readFileSync(0, 'utf8')) as Record<string, string>;
process.stdout.write(JSON.stringify(Object.fromEntries(
  Object.entries(sources).map(([path, source]) => [path, prose(source)]),
)));
