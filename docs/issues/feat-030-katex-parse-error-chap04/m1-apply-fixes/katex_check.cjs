'use strict';
const fs = require('fs');
const Module = require('module');

function fail(msg) {
  process.stderr.write(msg + '\n');
  process.exit(1);
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length !== 2) {
    fail('usage: katex_check.cjs <md> <extension_js>');
  }
  const [mdPath, extPath] = args;

  console.warn = () => {};

  const origLoad = Module._load;
  Module._load = function (request, parent, isMain) {
    if (request === 'vscode') {
      return {
        workspace: {
          getConfiguration: () => ({ get: (key, dflt) => dflt }),
          onDidChangeConfiguration: () => ({ dispose() {} }),
        },
        commands: { executeCommand() {} },
      };
    }
    return origLoad.apply(this, arguments);
  };

  const noopRuler = { after() {}, before() {}, push() {}, at() {} };
  const fakeMd = {
    use(plugin, options) {
      plugin(fakeMd, options);
      return fakeMd;
    },
    inline: { ruler: noopRuler, ruler2: noopRuler },
    block: { ruler: noopRuler },
    core: { ruler: noopRuler },
    renderer: { rules: {} },
  };

  try {
    const ext = require(extPath);
    const api = await ext.activate({ subscriptions: [] });
    api.extendMarkdownIt(fakeMd);
  } catch (e) {
    fail(`cannot load extension: ${extPath}: ${e && e.message}`);
  }

  const rules = fakeMd.renderer.rules;
  if (typeof rules.math_block !== 'function' || typeof rules.math_inline !== 'function') {
    fail('extension did not register math_block and math_inline');
  }

  let text;
  try {
    text = fs.readFileSync(mdPath, 'utf8');
  } catch (e) {
    fail(`cannot read md: ${mdPath}: ${e && e.message}`);
  }
  const L = text.split('\n');
  const lines = [];
  const isErr = (html) => String(html).includes('katex-error');

  let i = 0;
  while (i < L.length) {
    if (L[i].trim() === '$$') {
      let j = i + 1;
      while (j < L.length && L[j].trim() !== '$$') j++;
      const content = L.slice(i + 1, j).join('\n');
      if (isErr(rules.math_block([{ content }], 0))) lines.push(i + 1);
      i = j + 1;
    } else {
      for (const m of L[i].matchAll(/\$([^$\n]+?)\$/g)) {
        if (isErr(rules.math_inline([{ content: m[1] }], 0))) lines.push(i + 1);
      }
      i++;
    }
  }
  lines.sort((a, b) => a - b);
  process.stdout.write(JSON.stringify({ errors: lines.length, lines }) + '\n');
}

main().catch((e) => fail(`cannot load extension: ${e && e.message}`));
