// Joins src/* in order into the single deliverable, lantern/index.html. No bundling, no minifying.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), src = path.join(root, 'src');
const WORKER = /^(01|02|05b|06|07|07b|08|08b|09.*|11b)-/;                 // these also run inside the zone workers (12b-world.js cuts them out of the page by these marks)
const out = fs.readdirSync(src).sort().map(f => { const t = fs.readFileSync(path.join(src, f), 'utf8').trimEnd(); return WORKER.test(f) ? '//#w+\n' + t + '\n//#w-' : t; }).join('\n\n') + '\n';
fs.writeFileSync(path.join(root, 'index.html'), out); console.log('index.html', (out.length / 1024).toFixed(0) + ' KB');

// a page with a syntax error shows nothing at all, so check it here
import { execFileSync } from 'node:child_process'; import os from 'node:os'; const tmp = path.join(os.tmpdir(), 'lantern-check.mjs'), a = out.indexOf('<script type="module">') + 22; fs.writeFileSync(tmp, out.slice(a, out.indexOf('</script>', a))); try { execFileSync(process.execPath, ['--check', tmp], { stdio: 'pipe' }); } catch (e) { console.log(String(e.stderr).slice(0, 600)); process.exitCode = 1; } fs.unlinkSync(tmp);
