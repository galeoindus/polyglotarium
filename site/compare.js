// Compare the browser engine against the Python engine on the same sentences.
// Usage: node site/compare.js
//
// This file is an ES module because package.json sets "type": "module".

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import './engine.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const data = JSON.parse(fs.readFileSync(path.join(here, 'bundle.json'), 'utf8'));
const ref = JSON.parse(fs.readFileSync(path.join(here, 'reference.json'), 'utf8'));

const T = new globalThis.Polyglot.Translator(data);

let pass = 0;
const fails = [];
for (const c of ref) {
  let got;
  try {
    got = T.translate(c.in).text;
  } catch (e) {
    got = 'ERROR: ' + e.message;
  }
  if (got === c.out) pass += 1;
  else fails.push({ input: c.in, python: c.out, js: got });
}

console.log(`match ${pass}/${ref.length}`);
for (const f of fails) {
  console.log('\nIN     ' + f.input);
  console.log('PY     ' + f.python);
  console.log('JS     ' + f.js);
}
process.exitCode = fails.length ? 1 : 0;
