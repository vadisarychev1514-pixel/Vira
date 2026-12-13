// Headless test of the Vira NotebookController in extension.js.
// Mocks the `vscode` module, activates the extension, captures the
// registered controller, then executes real cells through the real
// ./lang compiler and asserts on the produced cell outputs.
// Run: node tools/vscode-vira/test/notebook.test.js
const Module = require("module");
const path = require("path");
const assert = require("assert");

const enc = new TextEncoder();
const dec = new TextDecoder();

const controllers = [];
let openNotebookCb = null;

class NotebookCellOutput {
  constructor(items) {
    this.items = items;
  }
}
const NotebookCellOutputItem = {
  text: (v, mime) => ({ mime: mime || "text/plain", data: enc.encode(String(v)) }),
  stdout: (v) => ({ mime: "application/vnd.code.notebook.stdout", data: enc.encode(String(v)) }),
  stderr: (v) => ({ mime: "application/vnd.code.notebook.stderr", data: enc.encode(String(v)) }),
  error: (e) => ({
    mime: "application/vnd.code.notebook.error",
    data: enc.encode(String((e && e.message) || e)),
  }),
};

const fakeVscode = {
  window: {
    activeTextEditor: undefined,
    createOutputChannel: () => ({
      show() {},
      append() {},
      appendLine() {},
      dispose() {},
    }),
  },
  workspace: {
    notebookDocuments: [],
    textDocuments: [],
    workspaceFolders: undefined,
    getConfiguration: () => ({ get: (_k, dflt) => dflt }),
    onDidOpenNotebookDocument: (cb) => {
      openNotebookCb = cb;
      return { dispose() {} };
    },
    onDidOpenTextDocument: () => ({ dispose() {} }),
    onDidSaveTextDocument: () => ({ dispose() {} }),
    onDidChangeTextDocument: () => ({ dispose() {} }),
    onDidCloseTextDocument: () => ({ dispose() {} }),
    openTextDocument: async () => ({ save: async () => {} }),
  },
  languages: {
    registerCodeLensProvider: () => ({ dispose() {} }),
    registerCompletionItemProvider: () => ({ dispose() {} }),
    registerHoverProvider: () => ({ dispose() {} }),
    registerDefinitionProvider: () => ({ dispose() {} }),
    registerRenameProvider: () => ({ dispose() {} }),
    registerDocumentFormattingEditProvider: () => ({ dispose() {} }),
    createDiagnosticCollection: () => ({
      delete() {},
      set() {},
      dispose() {},
    }),
  },
  commands: {
    registerCommand: () => ({ dispose() {} }),
  },
  notebooks: {
    createNotebookController: (id, notebookType, label, handler) => {
      const controller = {
        id,
        notebookType,
        label,
        executeHandler: handler,
        supportedLanguages: undefined,
        affinities: [],
        updateNotebookAffinity(nb, aff) {
          this.affinities.push({ nb, aff });
        },
        createNotebookCellExecution(cell) {
          return cell.__execution;
        },
        dispose() {},
      };
      controllers.push(controller);
      return controller;
    },
  },
  NotebookCellKind: { Markup: 1, Code: 2 },
  NotebookControllerAffinity: { Default: 1, Preferred: 2 },
  NotebookCellOutput,
  NotebookCellOutputItem,
  Range: class Range {
    constructor(a, b, c, d) {
      this.a = a; this.b = b; this.c = c; this.d = d;
    }
  },
  CodeLens: class CodeLens {
    constructor(range, command) {
      this.range = range;
      this.command = command;
    }
  },
};

const origLoad = Module._load;
Module._load = function (request, ...args) {
  if (request === "vscode") return fakeVscode;
  return origLoad.call(this, request, ...args);
};

const ext = require(path.join(__dirname, "..", "extension.js"));

function makeExecution(cell) {
  const ex = {
    cell,
    executionOrder: undefined,
    ended: "never",
    token: {
      isCancellationRequested: false,
      onCancellationRequested: () => ({ dispose() {} }),
    },
    start() {},
    end(success) {
      this.ended = success;
    },
    async clearOutput() {},
    async replaceOutput(out) {
      cell.__outputs = Array.isArray(out) ? out : [out];
    },
    async appendOutput(out) {
      const arr = Array.isArray(out) ? out : [out];
      cell.__outputs = (cell.__outputs || []).concat(arr);
    },
  };
  cell.__execution = ex;
  return ex;
}

function makeCell(code, languageId) {
  const cell = {
    kind: fakeVscode.NotebookCellKind.Code,
    index: 0,
    document: {
      languageId: languageId || "vira",
      getText: () => code,
    },
  };
  makeExecution(cell);
  return cell;
}

function outputText(cell) {
  let s = "";
  for (const o of cell.__outputs || []) {
    for (const item of o.items) s += dec.decode(item.data) + "\n";
  }
  return s;
}

async function main() {
  const repoRoot = path.resolve(__dirname, "..", "..", "..");
  const nbPath = path.join(repoRoot, "docs", "УЧЕБНИК.ipynb");
  const fakeNotebook = {
    uri: { scheme: "file", fsPath: nbPath },
    notebookType: "jupyter-notebook",
    metadata: {
      kernelspec: { display_name: "Vira", language: "vira", name: "vira" },
      language_info: { file_extension: ".lang", name: "vira" },
    },
  };

  const context = { subscriptions: [] };
  ext.activate(context);

  assert.strictEqual(controllers.length, 1, "exactly one notebook controller registered");
  const controller = controllers[0];
  assert.strictEqual(controller.id, "vira");
  assert.strictEqual(controller.notebookType, "jupyter-notebook");
  assert.strictEqual(typeof controller.executeHandler, "function");
  assert.ok(
    Array.isArray(controller.supportedLanguages) &&
      controller.supportedLanguages.indexOf("vira") >= 0,
    "controller supports vira cells"
  );
  assert.strictEqual(typeof openNotebookCb, "function", "onDidOpenNotebookDocument subscribed");

  openNotebookCb(fakeNotebook);
  assert.strictEqual(controller.affinities.length, 1, "Preferred affinity set for Vira notebook");
  assert.strictEqual(
    controller.affinities[0].aff,
    fakeVscode.NotebookControllerAffinity.Preferred
  );

  // 1) Happy path: build + run a cell through the real ./lang.
  const ok = makeCell("int main() {\n    print(\"Hello\", 40 + 2)\n    return 0\n}\n");
  await controller.executeHandler([ok], fakeNotebook, controller);
  assert.strictEqual(ok.__execution.ended, true, "ok cell ended with success");
  assert.ok(outputText(ok).indexOf("Hello 42") >= 0, "ok cell output has Hello 42: " + outputText(ok));

  // 2) Build failure: red X + compiler diagnostics in the output.
  const bad = makeCell("int main() { this is not vira !!! }\n");
  await controller.executeHandler([bad], fakeNotebook, controller);
  assert.strictEqual(bad.__execution.ended, false, "bad cell ended with failure");
  assert.ok(outputText(bad).length > 0, "bad cell shows diagnostics");

  // 3) Program exits nonzero: stdout preserved, failure reported.
  const rc = makeCell("int main() {\n    print(\"before\")\n    return 3\n}\n");
  await controller.executeHandler([rc], fakeNotebook, controller);
  assert.strictEqual(rc.__execution.ended, false, "rc cell ended with failure");
  assert.ok(outputText(rc).indexOf("before") >= 0, "rc cell keeps stdout: " + outputText(rc));

  ext.deactivate();
  console.log("VSCODE_NB_OK");
}

main().then(
  () => {},
  (e) => {
    console.error(e && e.stack ? e.stack : e);
    process.exit(1);
  }
);
