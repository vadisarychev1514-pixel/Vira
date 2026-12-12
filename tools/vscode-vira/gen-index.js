// Generates prelude-index.json: [[name, signature], ...] for every
// prelude function, used by extension.js for completion/hover.
// Source of truth: runtime/prelude/<lib>.lang (manifest.txt) with
// "#@@fn <name>" markers — the same files the lazy prelude loader
// in compiler/08_driver.lang consumes. Fallback: runtime/prelude.lang.
// Run: node tools/vscode-vira/gen-index.js
const fs = require("fs");
const path = require("path");

const extDir = __dirname;
const repoRoot = path.resolve(extDir, "..", "..");
const preludeDir = path.join(repoRoot, "runtime", "prelude");
const manifestPath = path.join(preludeDir, "manifest.txt");

function parseLib(text, out) {
  const lines = text.split("\n");
  let i = 0;
  while (i < lines.length) {
    const ln = lines[i];
    if (ln.startsWith("#@@fn ")) {
      const name = ln.slice(6).trim().split(/\s+/)[0];
      let sig = "";
      for (let j = i + 1; j < lines.length; j++) {
        const t = lines[j].trim();
        if (t === "" || t.startsWith("#")) continue;
        sig = t;
        break;
      }
      if (sig.endsWith("{")) sig = sig.slice(0, -1).trim();
      out.push([name, sig]);
    }
    i++;
  }
}

const pairs = [];
if (fs.existsSync(manifestPath)) {
  for (const lf of fs.readFileSync(manifestPath, "utf8").split("\n")) {
    const name = lf.trim();
    if (!name) continue;
    const p = path.join(preludeDir, name);
    if (fs.existsSync(p)) parseLib(fs.readFileSync(p, "utf8"), pairs);
  }
}
if (pairs.length === 0) {
  const full = path.join(repoRoot, "runtime", "prelude.lang");
  if (fs.existsSync(full)) parseLib(fs.readFileSync(full, "utf8"), pairs);
}

const seen = new Set();
const uniq = [];
for (const [n, s] of pairs) {
  if (!seen.has(n)) {
    seen.add(n);
    uniq.push([n, s]);
  }
}

const outPath = path.join(extDir, "prelude-index.json");
fs.writeFileSync(outPath, JSON.stringify(uniq));
console.log(`prelude-index.json: ${uniq.length} functions -> ${outPath}`);
