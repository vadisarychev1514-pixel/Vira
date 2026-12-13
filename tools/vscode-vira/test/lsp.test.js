// Headless test of the langconc LSP providers in extension.js.
// Mocks the `vscode` module, activates the extension, then asserts:
// completion (keywords/types/builtins + 1864 prelude signatures,
// trigger characters '.' and ':'), hover with a Vira signature for a
// prelude function, and diagnostics from the real ./lang check with
// the correct line/column/code/source plus [vira-lsp] trace lines in
// the Vira output channel.
// Run: node tools/vscode-vira/test/lsp.test.js
const Module = require('module');
const path = require('path');
const fs = require('fs');
const os = require('os');
const assert = require('assert');

const repoRoot = path.resolve(__dirname, '..', '..', '..');
let compProvider = null;
let compTriggers = null;
let hoverProvider = null;
let defProvider = null;
let openCb = null;
let diagSet = null;
const logs = [];

class Range {
  constructor(a, b, c, d) {
    this.start = { line: a, character: b };
    this.end = { line: c, character: d };
  }
}
class MarkdownString { constructor(v) { this.value = v; } }
class Hover { constructor(contents, range) { this.contents = contents; this.range = range; } }
class CompletionItem { constructor(label, kind) { this.label = label; this.kind = kind; } }
class SnippetString { constructor(v) { this.value = v; } }
class Diagnostic {
  constructor(range, message, severity) { this.range = range; this.message = message; this.severity = severity; }
}
class Position { constructor(line, character) { this.line = line; this.character = character; } }
class Location { constructor(uri, range) { this.uri = uri; this.range = range; } }
class Uri {
  constructor(fsPath) { this.scheme = 'file'; this.fsPath = fsPath; }
  toString() { return 'file://' + this.fsPath; }
  static file(p) { return new Uri(p); }
}

const fake = {
  window: {
    activeTextEditor: undefined,
    createOutputChannel: () => ({
      show() {},
      append() {},
      appendLine(s) { logs.push(s); },
      dispose() {},
    }),
  },
  workspace: {
    notebookDocuments: [],
    textDocuments: [],
    workspaceFolders: [{ uri: { fsPath: repoRoot } }],
    getWorkspaceFolder: () => ({ uri: { fsPath: repoRoot } }),
    getConfiguration: () => ({ get: (_k, d) => d }),
    onDidOpenNotebookDocument: () => ({ dispose() {} }),
    onDidOpenTextDocument: (cb) => { openCb = cb; return { dispose() {} }; },
    onDidSaveTextDocument: () => ({ dispose() {} }),
    onDidChangeTextDocument: () => ({ dispose() {} }),
    onDidCloseTextDocument: () => ({ dispose() {} }),
  },
  languages: {
    registerCodeLensProvider: () => ({ dispose() {} }),
    registerCompletionItemProvider: (_sel, provider, ...trg) => {
      compProvider = provider; compTriggers = trg; return { dispose() {} };
    },
    registerHoverProvider: (_sel, provider) => { hoverProvider = provider; return { dispose() {} }; },
    registerDefinitionProvider: (_sel, provider) => { defProvider = provider; return { dispose() {} }; },
    registerRenameProvider: () => ({ dispose() {} }),
    registerDocumentFormattingEditProvider: () => ({ dispose() {} }),
    createDiagnosticCollection: () => ({
      delete() {},
      set(uri, diags) { diagSet = { uri, diags }; },
      dispose() {},
    }),
  },
  commands: { registerCommand: () => ({ dispose() {} }) },
  CompletionItem, SnippetString, MarkdownString, Hover, Range, Diagnostic, Position, Location, Uri,
  CompletionItemKind: { Keyword: 14, TypeParameter: 25, Function: 3, Class: 7, Module: 9 },
  DiagnosticSeverity: { Error: 1, Warning: 2, Information: 3, Hint: 4 },
};

const origLoad = Module._load;
Module._load = function (req, ...a) {
  if (req === 'vscode') return fake;
  return origLoad.call(this, req, ...a);
};

const ext = require(path.join(__dirname, '..', 'extension.js'));
ext.activate({ subscriptions: [] });

function makeDoc(text, fsPath) {
  const lines = text.split('\n');
  const uri = { scheme: 'file', fsPath, toString: () => 'file://' + fsPath };
  return {
    uri,
    languageId: 'langconc',
    version: 1,
    lineCount: lines.length,
    getText(range) {
      if (!range) return text;
      if (range.start.line === range.end.line) {
        return (lines[range.start.line] || '').slice(range.start.character, range.end.character);
      }
      return lines.slice(range.start.line, range.end.line + 1).join('\n');
    },
    getWordRangeAtPosition(pos) {
      const line = lines[pos.line] || '';
      let s = pos.character;
      while (s > 0 && /[A-Za-z0-9_]/.test(line[s - 1])) s--;
      let e = pos.character;
      while (e < line.length && /[A-Za-z0-9_]/.test(line[e])) e++;
      if (e === s) return null;
      return new Range(pos.line, s, pos.line, e);
    },
    lineAt(n) {
      return { range: new Range(n, 0, n, (lines[n] || '').length), text: lines[n] || '' };
    },
  };
}

async function main() {
  const good = 'int main() {\n    dyn i64[] a = frac_make_i64(1, 2)\n    print(a[0])\n    return 0\n}\n';
  const doc = makeDoc(good, path.join(os.tmpdir(), 'vira_ext_lsp_good_' + process.pid + '.va'));
  assert.ok(compProvider, 'completion provider registered');
  assert.deepStrictEqual(compTriggers, ['.', ':']);
  const items = compProvider.provideCompletionItems(doc);
  const byLabel = new Map(items.map(i => [i.label, i]));
  assert.ok(byLabel.has('frac_make_i64'), 'prelude function in completion');
  assert.ok(byLabel.has('factorial'), 'builtin in completion');
  assert.ok(byLabel.has('epoll_create'), 'epoll builtin in completion');
  assert.ok(byLabel.has('while'), 'keyword in completion');
  assert.match(byLabel.get('frac_make_i64').detail, /frac_make_i64/);

  const col = good.split('\n')[1].indexOf('frac_make_i64') + 3;
  const hov = hoverProvider.provideHover(doc, { line: 1, character: col });
  assert.ok(hov, 'hover result for prelude function');
  assert.match(hov.contents.value, /```vira\ndyn i64\[\] frac_make_i64/);
  assert.ok(!byLabel.has('frac'), 'unimported std module not in general completion');

  // --- Модули std: квалифицированный доступ mod.member ---
  const modText = 'import "std/frac.va"\nint main() {\n    dyn i64[] a = frac.frac_make_i64(1, 2)\n    return 0\n}\n';
  const modDoc = makeDoc(modText, path.join(repoRoot, 'modprobe' + process.pid + '.va'));
  const memCol = modText.split('\n')[2].indexOf('frac_make_i64') + 3;
  assert.ok(defProvider, 'definition provider registered');

  const afterDot = modText.split('\n')[2].indexOf('frac.') + 5;
  const memItems = compProvider.provideCompletionItems(modDoc, { line: 2, character: afterDot });
  const memLabels = memItems.map(i => i.label);
  assert.ok(memLabels.includes('frac_make_i64'), 'qualified completion has module member: ' + memLabels.join(','));
  assert.ok(!memLabels.includes('factorial'), 'qualified completion is module-only');
  assert.ok(memLabels.includes('frac_add_i64'), 'qualified completion has other frac members');

  const genItems = compProvider.provideCompletionItems(modDoc, { line: 2, character: 5 });
  assert.ok(genItems.some(i => i.label === 'frac'), 'imported std module in general completion');

  const impItems = compProvider.provideCompletionItems(modDoc, { line: 0, character: 8 });
  assert.ok(impItems.some(i => i.label === 'std/frac.va'), 'import-path completion lists std files');

  const mh = hoverProvider.provideHover(modDoc, { line: 2, character: memCol });
  assert.ok(mh, 'hover on qualified member');
  assert.match(mh.contents.value, /dyn i64\[\] frac_make_i64\(i64 n, i64 d\)/);
  assert.match(mh.contents.value, /Публичный член модуля/);

  const modCol = modText.split('\n')[2].indexOf('frac.') + 2;
  const modHov = hoverProvider.provideHover(modDoc, { line: 2, character: modCol });
  assert.ok(modHov, 'hover on module name');
  assert.match(modHov.contents.value, /Модуль Vira/);

  const loc = defProvider.provideDefinition(modDoc, { line: 2, character: memCol });
  assert.ok(loc, 'definition for qualified member');
  assert.ok(/std[\/\\]frac\.va$/.test(loc.uri.fsPath), 'definition points into std/frac.va: ' + loc.uri.fsPath);
  assert.strictEqual(typeof loc.range.line, 'number');

  // --- Алиас импорта: import "std/frac.va" as f; ---
  const aliasText = 'import "std/frac.va" as f;\nint main() {\n    dyn i64[] a = f.frac_make_i64(1, 2)\n    return 0\n}\n';
  const aliasDoc = makeDoc(aliasText, path.join(repoRoot, 'aliasprobe' + process.pid + '.va'));
  const aliasLine = aliasText.split('\n')[2];
  const aliasAfterDot = aliasLine.indexOf('f.') + 2;
  const aliasMemItems = compProvider.provideCompletionItems(aliasDoc, { line: 2, character: aliasAfterDot });
  const aliasMemLabels = aliasMemItems.map(i => i.label);
  assert.ok(aliasMemLabels.includes('frac_make_i64'), 'aliased member completion has frac_make_i64: ' + aliasMemLabels.join(','));
  assert.ok(aliasMemLabels.includes('frac_add_i64'), 'aliased member completion has other frac members');

  const aliasGenItems = compProvider.provideCompletionItems(aliasDoc, { line: 2, character: 5 });
  assert.ok(aliasGenItems.some(i => i.label === 'f'), 'alias std module in general completion');
  assert.ok(!aliasGenItems.some(i => i.label === 'frac'), 'real module name not in general completion when only aliased');

  const aliasCol = aliasLine.indexOf('frac_make_i64') + 3;
  const aliasHov = hoverProvider.provideHover(aliasDoc, { line: 2, character: aliasCol });
  assert.ok(aliasHov, 'hover on aliased member');
  assert.match(aliasHov.contents.value, /dyn i64\[\] frac_make_i64\(i64 n, i64 d\)/);

  const aliasLoc = defProvider.provideDefinition(aliasDoc, { line: 2, character: aliasCol });
  assert.ok(aliasLoc, 'definition for aliased member');
  assert.ok(/std[\/\\]frac\.va$/.test(aliasLoc.uri.fsPath), 'aliased definition points into std/frac.va: ' + aliasLoc.uri.fsPath);
  assert.strictEqual(typeof aliasLoc.range.line, 'number');

  // Документ без импортов: std-модулей в общем completion нет.
  const noImpItems = compProvider.provideCompletionItems(doc, { line: 1, character: 5 });
  assert.ok(!noImpItems.some(i => i.label === 'olymp'), 'no std module labels without imports (olymp)');
  assert.ok(!noImpItems.some(i => i.label === 'frac'), 'no std module labels without imports (frac)');

  // Непубличный/несуществующий член: hover и definition дают ничего.
  const badMem = 'int main() {\n    dyn i64[] a = frac.no_such_fn(1, 2)\n    return 0\n}\n';
  const badMemDoc = makeDoc(badMem, path.join(os.tmpdir(), 'vira_ext_lsp_badmem_' + process.pid + '.va'));
  const badCol = badMem.split('\n')[1].indexOf('no_such_fn') + 3;
  assert.strictEqual(hoverProvider.provideHover(badMemDoc, { line: 1, character: badCol }), undefined);
  assert.strictEqual(defProvider.provideDefinition(badMemDoc, { line: 1, character: badCol }), null);

  const bad = 'int main() {\n    i32 x = 1\n    y = 2\n    return 0\n}\n';
  const badPath = path.join(os.tmpdir(), 'vira_ext_lsp_bad_' + process.pid + '.va');
  fs.writeFileSync(badPath, bad);
  const badDoc = makeDoc(bad, badPath);
  assert.strictEqual(typeof openCb, 'function', 'onDidOpenTextDocument subscribed');
  openCb(badDoc);
  for (let i = 0; i < 100 && !diagSet; i++) {
    await new Promise(r => setTimeout(r, 100));
  }
  try { fs.unlinkSync(badPath); } catch (_) {}
  assert.ok(diagSet, 'diagnostics published');
  assert.ok(diagSet.diags.length >= 1, 'at least one diagnostic');
  const d = diagSet.diags[0];
  assert.strictEqual(d.range.start.line, 2, JSON.stringify(d));
  assert.strictEqual(d.range.start.character, 4, JSON.stringify(d));
  assert.strictEqual(d.range.end.character, 5, JSON.stringify(d));
  assert.strictEqual(d.code, 'VA201');
  assert.strictEqual(d.source, 'vira');
  assert.match(d.message, /undefined variable y at line 3/);
  assert.ok(logs.some(s => s.indexOf('[vira-lsp] check start') === 0), logs.join('\n'));
  assert.ok(logs.some(s => s.indexOf('[vira-lsp] compiler:') === 0), logs.join('\n'));
  assert.ok(logs.some(s => s.indexOf('[vira-lsp] check done') === 0), logs.join('\n'));
  console.log('VSCODE_LSP_OK');
}

main().then(
  () => process.exit(0),
  (e) => { console.error(e && e.stack ? e.stack : e); process.exit(1); }
);
