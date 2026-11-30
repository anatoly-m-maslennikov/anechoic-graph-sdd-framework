import ts from 'typescript';
import { parse } from 'svelte/compiler';
import { readFileSync } from 'node:fs';

type SourceFile = ts.SourceFile & {
  parseDiagnostics: readonly ts.Diagnostic[]
};
type FunctionSize = [number, string, number, number, number];
type SourceSize = [number, FunctionSize[]];

function nestingDepth(node: ts.Node): number {
  if (ts.isFunctionLike(node) || ts.isClassLike(node)) return 0;
  const level = Number(ts.isIfStatement(node) ||
    ts.isIterationStatement(node, false) || ts.isTryStatement(node) ||
    ts.isSwitchStatement(node));
  let maximum = level;
  ts.forEachChild(node, child => {
    const elseIf = ts.isIfStatement(node) && child === node.elseStatement &&
      ts.isIfStatement(child);
    maximum = Math.max(maximum, level + nestingDepth(child) - Number(elseIf));
  });
  return maximum;
}

function statements(node: ts.Node, nested: boolean): number {
  const declaration = ts.isStatement(node) && !ts.isBlock(node) &&
    !ts.isEmptyStatement(node);
  if (!nested && (ts.isFunctionLike(node) || ts.isClassLike(node))) {
    return Number(declaration);
  }
  let count = Number(declaration);
  if (ts.isArrowFunction(node) && !ts.isBlock(node.body)) count++;
  ts.forEachChild(node, child => { count += statements(child, nested); });
  return count;
}

function functionName(node: ts.FunctionLikeDeclarationBase, tree: SourceFile) {
  if (ts.isConstructorDeclaration(node)) return 'constructor';
  if ('name' in node && node.name) return (node.name as ts.Node).getText(tree);
  const parent = node.parent;
  if (ts.isVariableDeclaration(parent) || ts.isPropertyAssignment(parent)) {
    return parent.name.getText(tree);
  }
  return '<anonymous>';
}

function readScript(path: string, source: string, offset: number): SourceSize {
  const tree = ts.createSourceFile(path, source, ts.ScriptTarget.Latest, true) as
    SourceFile;
  if (tree.parseDiagnostics.length) {
    const { messageText } = tree.parseDiagnostics[0];
    const diagnostic = ts.flattenDiagnosticMessageText(messageText, ' ');
    throw new Error(path + ': ' + diagnostic);
  }
  const functions: FunctionSize[] = [];
  function visit(node: ts.Node) {
    if (ts.isFunctionLike(node) && 'body' in node && node.body) {
      const params = node.parameters.filter(param =>
        !(ts.isIdentifier(param.name) && param.name.text === 'this')).length;
      const { line } = tree.getLineAndCharacterOfPosition(node.getStart(tree));
      functions.push([
        offset + line + 1,
        functionName(node, tree),
        ts.isBlock(node.body) ? statements(node.body, false) : 1,
        nestingDepth(node.body),
        params,
      ]);
    }
    ts.forEachChild(node, visit);
  }
  visit(tree);
  return [statements(tree, true), functions];
}

function sourceSize({ path, source }: { path: string; source: string }): SourceSize {
  if (!path.endsWith('.svelte')) return readScript(path, source, 0);
  const ast = parse(source, { filename: path });
  const size: SourceSize = [0, []];
  for (const block of [ast.module, ast.instance]) {
    if (!block) continue;
    const { start, end } = block.content;
    const offset = source.slice(0, start).split(/\r\n|[\n\r\u2028\u2029]/).length - 1;
    const [statements, functions] = readScript(path, source.slice(start, end), offset);
    size[0] += statements;
    size[1].push(...functions);
  }
  return size;
}

const input = JSON.parse(readFileSync(0, 'utf8')) as {
  path: string; source: string;
}[];
process.stdout.write(JSON.stringify(input.map(sourceSize)));
