// Resumable life-cycle runs: each finished row is appended to a checkpoint file at once, so a crash or restart
// loses at most the runs in flight. Rerunning the same command skips rows already in the checkpoint.
// Usage: node experiments/run_ckpt.mjs <ckpt-name> <n1,n2> <cond1,cond2> <nseeds 10|20> [--jobs N]
// Then: node experiments/run_ckpt.mjs --merge <ckpt-name> <results-name>   (adds the rows to results/<results-name>.json, replacing same (n, seed, cond))
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fork } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import * as jobs from './jobs.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const SEEDS = [11, 22, 33, 44, 55, 66, 77, 88, 99, 110], SEEDS20 = [...SEEDS, 121, 132, 143, 154, 165, 176, 187, 198, 209, 220];
const key = (r) => `${r.n}|${r.seed}|${r.cond}`;
if (process.argv[2] === '--worker') {
  process.on('message', ({ spec }) => { process.send({ row: jobs.v4cycle(spec) }); });
} else if (process.argv[2] === '--merge') {
  const [, , , ck, name] = process.argv;
  const rows = fs.readFileSync(path.join(here, 'results', `.ckpt_${ck}.jsonl`), 'utf8').trim().split('\n').map((l) => JSON.parse(l));
  const file = path.join(here, 'results', name + '.json');
  const old = fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')) : [];
  const nk = new Set(rows.map(key));
  const kept = old.filter((r) => !nk.has(key(r)));
  const sizes = [...new Set([...kept, ...rows].map((r) => r.n))].sort((a, b) => a - b);
  const merged = sizes.flatMap((n) => [...kept.filter((r) => r.n === n), ...rows.filter((r) => r.n === n).sort((a, b) => (a.cond < b.cond ? -1 : a.cond > b.cond ? 1 : a.seed - b.seed))]);
  fs.writeFileSync(file, JSON.stringify(merged, null, 1));
  console.log('merged', rows.length, 'rows into', name);
} else {
  const [ck, ns, cs, nseed] = process.argv.slice(2);
  const ji = process.argv.indexOf('--jobs'), NJ = ji > 0 ? +process.argv[ji + 1] : os.cpus().length;
  const cfile = path.join(here, 'results', `.ckpt_${ck}.jsonl`);
  const done = new Set(fs.existsSync(cfile) ? fs.readFileSync(cfile, 'utf8').trim().split('\n').filter(Boolean).map((l) => key(JSON.parse(l))) : []);
  const seeds = nseed === 'H' ? SEEDS20.slice(10) : +nseed === 20 ? SEEDS20 : SEEDS; // H: the held-out seeds 121-220 only
  const list = ns.split(',').map(Number).flatMap((n) => cs.split(',').flatMap((cond) => seeds.map((seed) => ({ n, seed, cond })))).filter((s) => !done.has(key(s)));
  console.log(ck, 'to run:', list.length, 'already done:', done.size);
  let next = 0, fin = 0;
  if (list.length) await new Promise((resolve) => {
    const ws = Array.from({ length: Math.min(NJ, list.length) }, () => fork(fileURLToPath(import.meta.url), ['--worker']));
    const feed = (w) => { if (next < list.length) w.send({ spec: list[next++] }); else w.kill(); };
    for (const w of ws) { w.on('message', ({ row }) => { fs.appendFileSync(cfile, JSON.stringify(row) + '\n'); fin++; if (fin % 20 === 0) console.log(ck, fin, '/', list.length); if (fin === list.length) { ws.forEach((x) => x.kill()); resolve(); } else feed(w); }); feed(w); }
  });
  console.log(ck, 'complete');
}
