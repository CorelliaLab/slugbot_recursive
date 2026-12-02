// Re-run only some conditions of a life-cycle sweep and merge them into its results file,
// so a change that touches one arm does not force the whole sweep to run again.
// Usage: node experiments/rerun_conds.mjs <cycle_outcomes|cycle_robust> cond1,cond2 [--jobs N]
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import * as jobs from './jobs.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
if (process.argv[2] === '--worker') {
  process.on('message', ({ i, spec }) => { process.send({ i, row: jobs.v4cycle(spec) }); });
} else {
  const [name, conds] = process.argv.slice(2);
  const ji = process.argv.indexOf('--jobs'), NJ = ji > 0 ? +process.argv[ji + 1] : os.cpus().length;
  const file = path.join(here, 'results', name + '.json');
  const rows = JSON.parse(fs.readFileSync(file, 'utf8'));
  const want = new Set(conds.split(','));
  const sizes = [...new Set(rows.map((r) => r.n))], seeds = [...new Set(rows.map((r) => r.seed))];
  const list = sizes.flatMap((n) => [...want].flatMap((cond) => seeds.map((seed) => ({ n, seed, cond }))));
  const out = new Array(list.length); let next = 0, done = 0;
  await new Promise((resolve) => {
    const ws = Array.from({ length: Math.min(NJ, list.length) }, () => fork(fileURLToPath(import.meta.url), ['--worker']));
    const feed = (w) => { if (next < list.length) { const i = next++; w.send({ i, spec: list[i] }); } else w.kill(); };
    for (const w of ws) { w.on('message', ({ i, row }) => { out[i] = row; if (++done === list.length) { ws.forEach((x) => x.kill()); resolve(); } else feed(w); }); feed(w); }
  });
  // keep the sweep's row order: by n, then condition order as already in the file (new conditions appended per n)
  const kept = rows.filter((r) => !want.has(r.cond));
  const merged = sizes.flatMap((n) => [...kept.filter((r) => r.n === n), ...out.filter((r) => r.n === n)]);
  fs.writeFileSync(file, JSON.stringify(merged, null, 1));
  console.log('merged', out.length, 'rows into', name);
}
