// One function per kind of experiment run. Each takes a plain-JSON spec and returns a plain-JSON row,
// so run_sweeps.mjs can farm them out to worker processes. Every run is seeded.
import { loadSim, run, mean } from './harness.mjs';

const q = (a, p) => a[Math.floor(p * (a.length - 1))];

// Length/width and head/tail widths of a set of points along a unit direction (ex, ey).
function shape(pts, c, ex, ey) {
  const along = pts.map((u) => (u.x - c.x) * ex + (u.y - c.y) * ey).sort((a, b) => a - b);
  const across = pts.map((u) => -(u.x - c.x) * ey + (u.y - c.y) * ex).sort((a, b) => a - b);
  const L = q(along, 0.95) - q(along, 0.05), W = q(across, 0.95) - q(across, 0.05);
  const width = (lo, hi) => { const s = pts.filter((u) => { const a = (u.x - c.x) * ex + (u.y - c.y) * ey; return a >= lo && a <= hi; }).map((u) => -(u.x - c.x) * ey + (u.y - c.y) * ex).sort((a, b) => a - b); return s.length > 2 ? q(s, 0.9) - q(s, 0.1) : 0; };
  const f = q(along, 0.95), r = q(along, 0.05);
  return { LW: L / W, head: width(f - 0.35 * L, f), tail: width(r, r + 0.35 * L) };
}

// ---------- v1: slug speed and shape vs tail lag (oracle COM, unicycle, scent at infinity) ----------
export function v1slug({ lag, seed }) {
  const sim = loadSim('v1-touch-slug.html', { seed });
  const pre = lag === 'round' ? { asym: 0, tail: 1, lag: 0, push: 0, leash: 1.5, settle: 2 } : { asym: 2, tail: 5, lag, push: 0.5, leash: 0.4, settle: 3 };
  Object.assign(sim.P, pre);
  sim.opt.wander = false; sim.build(false); sim.S = { x: 3000, y: 0 };
  const shapes = []; let x0 = 0;
  run(sim, 150, 1, (s, t) => {
    if (Math.abs(t - 40) < 1e-6) x0 = s.com().x;
    if (t > 40) {
      const c = s.com(), U = s.U.filter((u) => u.st !== 4), hx = s.S.x - c.x, hy = s.S.y - c.y, hl = Math.hypot(hx, hy) || 1;
      shapes.push({ ...shape(U, c, hx / hl, hy / hl), contacts: mean(U.map((u) => u.n)) });
    }
  });
  const sp = (sim.com().x - x0) / 110, avg = (k) => mean(shapes.map((s) => s[k]));
  return { lag, seed, speed: sp, speedFrac: sp / sim.P.v, LW: avg('LW'), head: avg('head'), tail: avg('tail'), contacts: avg('contacts') };
}

// ---------- v4: a preformed slug, in a long arena with the lamp far to the right ----------
function preformed(seed, params, n, elong = 1) {
  const sim = loadSim('v4-relay-cycle.html', { seed });
  Object.assign(sim.P, { food0: 0, slugmax: 1e9, lrange: 1e9 }, params, { n }); // preformed-slug runs: lamp far away but visible, to isolate slug mechanics
  sim.build();
  sim.AW = 400; sim.AH = 60; sim.env.lamp = { x: 196, y: 0 }; sim.env.foods = []; sim.env.empty = -1e9;
  const pts = [];
  for (let a = -12; a <= 12; a++) for (let b = -12; b <= 12; b++) { const x = 2 * (a + b / 2), y = 2 * b * 0.866; pts.push([x, y, x * x / elong + y * y * elong]); } // elong > 1: an elliptical blob, longer along x (more hops at the same N)
  pts.sort((p1, p2) => p1[2] - p2[2]);
  sim.U.forEach((u, i) => { u.x = -150 + pts[i][0]; u.y = pts[i][1]; u.m.h = 1e9; sim.BRAIN.setStage(u.m, 1, 2, sim.P); });
  return sim;
}
const slugMembers = (s) => s.U.filter((u) => u.m.stage === 2 && u.m.st !== 4);
function truthCom(pts) { let x = 0, y = 0; for (const u of pts) { x += u.x; y += u.y; } return { x: x / pts.length, y: y / pts.length }; }

// Slug speed and shape on own maps vs the oracle, and with a thick vs a thin skin.
// Cohesion-gated: speed and shape are measured on the largest touching body of slug robots only,
// and the share of the swarm in that body is reported, so a slug that falls apart cannot score well.
const largestBody = (s) => {
  const comp = s.components(), mem = slugMembers(s), cnt = new Map();
  for (const u of mem) cnt.set(comp.c[u.id], (cnt.get(comp.c[u.id]) || 0) + 1);
  let best = -1, bk = 0; for (const [c, k] of cnt) if (k > bk) { bk = k; best = c; }
  return mem.filter((u) => comp.c[u.id] === best);
};
export function v4slug({ n, seed, oracle, skin, extra = {} }) {
  const sim = preformed(seed, { skin, ...extra }, n);
  sim.opt.oracle = oracle ? 'pos' : false; // oracle: exact positions for the robots in each robot's own map
  let x0 = null; const shapes = [], shares = [], ncomp = [];
  run(sim, 50, 0.5, (s, t) => {
    const body = largestBody(s);
    if (!body.length) return;
    const c = truthCom(body);
    if (Math.abs(t - 10) < 1e-6) x0 = c.x;
    if (t > 10) { shapes.push(shape(body, c, 1, 0)); shares.push(body.length / n); ncomp.push(new Set(s.U.map((u) => s.components().c[u.id])).size); }
  });
  const body = largestBody(sim), c = body.length ? truthCom(body) : { x: x0 ?? 0 }, sp = x0 === null ? 0 : (c.x - x0) / 40, avg = (k) => mean(shapes.map((s) => s[k]));
  const stillSlug = sim.U.filter((u) => u.m.stage === 2).length / n;
  return { n, seed, oracle: !!oracle, skin, ...extra, speedFrac: sp / sim.P.v, LW: avg('LW'), headTail: avg('head') / Math.max(1e-6, avg('tail')), stillSlug,
    bodyShare: mean(shares), bodyShareEnd: body.length / n, components: mean(ncomp) };
}

// Map quality in a 50-robot slug vs one communication or sensing parameter.
export function v4maps({ axis, value, seed, n = 50, seconds = 60, extra = {} }) {
  const sim = preformed(seed, { [axis]: value, ...extra }, n);
  const qs = []; let bytes0 = 0;
  run(sim, seconds, 1, (s, t) => {
    if (Math.abs(t - 15) < 1e-6) bytes0 = s.U.reduce((a, u) => a + u.m.bytes, 0);
    if (t <= 15) return;
    const comp = s.components(); s.setTrueComp(comp);
    const mem = s.U.filter((u) => u.m.stage === 2);
    if (!mem.length) return;
    let complete = 0, spurious = 0, comErr = 0, mapErr = 0;
    for (const u of mem) {
      const c = comp.c[u.id], truth = comp.size[c];
      let hit = 0, k = 0; for (const id of u.m.map.keys()) { k++; if (s.U[id] && comp.c[id] === c) hit++; }
      complete += hit / truth; spurious += (k - hit) / k;
      const sc = s.score(u); comErr += sc.comErr; mapErr += sc.mapErr;
    }
    qs.push({ complete: complete / mem.length, spurious: spurious / mem.length, comErr: comErr / mem.length, mapErr: mapErr / mem.length });
  });
  const bytes = (sim.U.reduce((a, u) => a + u.m.bytes, 0) - bytes0) / (seconds - 15) / n;
  const avg = (k) => mean(qs.map((x) => x[k]));
  return { axis, value, seed, n, complete: avg('complete'), spurious: avg('spurious'), comErr: avg('comErr'), mapErr: avg('mapErr'), bytesPerRobotPerS: bytes, ...extra };
}

// Hop eccentricity of the true contact graph: for each robot, the most contacts to any robot in its component.
function eccentricity(s) {
  const U = s.U, ecc = [];
  for (let i = 0; i < U.length; i++) {
    const dist = new Map([[i, 0]]), qq = [i]; let mx = 0;
    while (qq.length) { const a = qq.shift(); for (const j of U[a].nb) if (!dist.has(j)) { const d = dist.get(a) + 1; dist.set(j, d); if (d > mx) mx = d; qq.push(j); } }
    ecc.push(mx);
  }
  return { mean: mean(ecc), max: Math.max(...ecc) };
}

// Map completeness vs message rate, for one (N, T) pair, plus the measured hop eccentricity.
export function v4scaling({ n, ttl, mhz, seed, loss = 10, elong = 1 }) {
  const sim = preformed(seed, { ttl, mhz, loss }, n, elong);
  const qs = [], hs = [];
  run(sim, 45, 1, (s, t) => {
    if (t <= 15) return;
    const comp = s.components();
    let complete = 0, k = 0;
    for (const u of s.U) { if (u.m.stage !== 2) continue; const c = comp.c[u.id]; let hit = 0; for (const id of u.m.map.keys()) if (comp.c[id] === c) hit++; complete += hit / comp.size[c]; k++; }
    if (k) qs.push(complete / k);
    if (t % 5 === 0) hs.push(eccentricity(s).mean);
  });
  return { n, ttl, mhz, loss, elong, seed, complete: mean(qs), hop: mean(hs) };
}

// One full life cycle from starvation, on a fixed horizon. Outcome metrics are measured against ground truth.
// A robot "joined" if it was ever in a slug and "culminated" if it ever reached culmination, in any cycle,
// within the horizon. blockedJumps counts the times the v2 rumor rule would have dragged a mid-slug robot
// into a later cycle (now refused); jumps is a coarse 0.5 s check of the same thing from outside.
export const CONDS = {
  default: {}, oracle: {}, oracleslug: {}, oraclepos: {}, slowcomms: { mhz: 0.5 }, lossy: { loss: 60 }, norelay: { relay: 0 }, nomap: { nomap: 1 },
  pair1: { pairerr: 1 }, pair2: { pairerr: 2 }, pair5: { pairerr: 5 },
  settle30: { settleT: 30 }, nolightlimit: { lrange: 1e9 }, hearall: { deaf: 0 }, nolisten: { listen: 0 },
  // iteration 02. Baseline: no relay, every robot heads for the lamp on its own sensor (maps still decide slug onset and culmination)
  photo: { photo: 1, relay: 0 },
  // dim lamp (lmode 1): one photodiode per robot, no bearing, shallow 8-level gradient, per-robot drifting offset.
  // dim: own maps + plane fit of the light levels across the map; dimnofit: own maps, no fit; dimphoto: lone run-and-tumble; dimnomap: touch only.
  // dimw*: the same with white noise instead of a drifting offset (a lone robot can average it away).
  dim: { lmode: 1, gfit: 1, siteI: 1 }, dimnofit: { lmode: 1, siteI: 1 }, dimphoto: { lmode: 1, photo: 1, relay: 0, siteI: 1 }, dimnomap: { lmode: 1, nomap: 1, siteI: 1 },
  dimw: { lmode: 1, gfit: 1, siteI: 1, lsd: 0, lw: 0.1 }, dimwphoto: { lmode: 1, photo: 1, relay: 0, siteI: 1, lsd: 0, lw: 0.1 },
  // radio budgets: broadcast of not-yet-sent entries at 1 Hz with 8 s lifetimes; unicast at 1 Hz
  bcast: { bcast: 1, mhz: 1, ttl: 8 }, hz1: { mhz: 1 }, hz1t8: { mhz: 1, ttl: 8 },
  // mechanism: entry lifetime alone, and oracles that separate freshness, current contact and membership memory
  ttl1: { ttl: 1 }, ttl2: { ttl: 2 }, ttl8: { ttl: 8 }, oracleposf: {}, oracleposc: {}, oraclewin: {},
  // biology: refractory period, and starting with food
  refr0: { refr: 0 }, refr1: { refr: 1 }, food: { food0: 3 },
  // hardware stress: compass bias, neighbours' motors deafen, short noisy lamp, high pairing error
  yb15: { yb0: 15 }, yb30: { yb0: 30 }, deafnb: { deafnb: 1 }, lampnoisy: { lrange: 30, ln: 30 }, pair15: { pairerr: 15 },
  // iteration 03 (experiments/PREREG_iter03.md). Dim-lamp controls that can fail: each slug robot on its own temporal gradient (dimind),
  // plane fit on levels shuffled across map members (dimperm); and a gradient-steepness axis (lgain 0.5 / 2) for dim, dimind, dimphoto.
  dimind: { lmode: 1, gind: 1, siteI: 1 }, dimperm: { lmode: 1, gfit: 1, gperm: 1, siteI: 1 },
  dimlo: { lmode: 1, gfit: 1, siteI: 1, lgain: 0.5 }, dimindlo: { lmode: 1, gind: 1, siteI: 1, lgain: 0.5 }, dimphotolo: { lmode: 1, photo: 1, relay: 0, siteI: 1, lgain: 0.5 },
  dimhi: { lmode: 1, gfit: 1, siteI: 1, lgain: 2 }, dimindhi: { lmode: 1, gind: 1, siteI: 1, lgain: 2 }, dimphotohi: { lmode: 1, photo: 1, relay: 0, siteI: 1, lgain: 2 },
  // every hardware stress at once (the iteration 02 Builder's combination), for own maps and touch-only steering
  combo: { bcast: 1, mhz: 1, ttl: 8, deafnb: 1, yb0: 15, pairerr: 5, lrange: 30, ln: 30 },
  combonomap: { bcast: 1, mhz: 1, ttl: 8, deafnb: 1, yb0: 15, pairerr: 5, lrange: 30, ln: 30, nomap: 1 },
  // the mechanism contrasts under the buildable radio
  bcastnomap: { bcast: 1, mhz: 1, ttl: 8, nomap: 1 }, bcastpos: { bcast: 1, mhz: 1, ttl: 8 }, bcastposc: { bcast: 1, mhz: 1, ttl: 8 }, bcastwin: { bcast: 1, mhz: 1, ttl: 8 },
  // smoothing vs membership: touching component, no memory, COM low-pass filtered with tau = ttl
  oraclelp: {},
  // a feeding test with enough food to matter: more patches, each lasting longer
  feed: { food0: 6, eat: 4 },
};
const ORACLE = { oracle: true, oracleslug: 'slug', oraclepos: 'pos', oracleposf: 'posf', oracleposc: 'posc', oraclewin: 'win', oraclelp: 'lp', bcastpos: 'pos', bcastposc: 'posc', bcastwin: 'win' };
export function v4cycle({ n, seed, cond, over: extra = {}, T = 600 }) {
  const sim = loadSim('v4-relay-cycle.html', { seed });
  Object.assign(sim.P, { food0: 0, n, regrow: 1e9 }, CONDS[cond] || {}, extra);
  sim.build();
  if (ORACLE[cond]) sim.opt.oracle = ORACLE[cond];
  const L = sim.env.lamp, marks = {}; let maxGrow = 0, maxSlugs = 0, slugCom0 = null, arrival = null, frontDist = null, growCount = 0, jumps = 0;
  let slugBytes = 0, slugRobotS = 0, lastBytes = sim.U.map((u) => u.m.bytes); const everStalk = new Set(), everDisp = new Set();
  const everSlug = new Set(), everGrow = new Set(), prev = sim.U.map((u) => [u.m.cycle, u.m.stage]);
  const comps = (sel) => { // bodies among the selected robots: linked by gaps under one robot-width (4 r centre to centre)
    const idx = sim.U.map((u, i) => (sel(u) ? i : -1)).filter((i) => i >= 0), seen = new Set(), out = [];
    for (const i of idx) { if (seen.has(i)) continue; const c = [i]; seen.add(i); for (let k = 0; k < c.length; k++) { const a = sim.U[c[k]]; for (const j of idx) if (!seen.has(j) && Math.hypot(sim.U[j].x - a.x, sim.U[j].y - a.y) < 4) { seen.add(j); c.push(j); } } out.push(c); }
    return out;
  };
  run(sim, T, 0.5, (s, t) => {
    const U = s.U;
    U.forEach((u, i) => { const [c0, s0] = prev[i]; if (u.m.cycle > c0 && s0 >= 2 && u.m.stage >= 2) jumps++; prev[i] = [u.m.cycle, u.m.stage]; });
    if (!marks.pace && U.some((u) => u.m.pace && u.m.stage === 1)) marks.pace = t;
    for (const u of U) { if (u.m.stage >= 2) everSlug.add(u.id); if (u.m.stage >= 3) everGrow.add(u.id); if (u.m.stage === 4) { everDisp.add(u.id); if (u.m.role === 'stalk') everStalk.add(u.id); } }
    U.forEach((u, i) => { if (u.m.stage === 2) { slugBytes += u.m.bytes - lastBytes[i]; slugRobotS += 0.5; } lastBytes[i] = u.m.bytes; });
    const slugs = comps((u) => u.m.stage === 2).filter((c) => c.length >= 3);
    if (slugs.length > maxSlugs) maxSlugs = slugs.length;
    if (!marks.slug && slugs.length) { marks.slug = t; }
    if (marks.slug && !slugCom0 && t - marks.slug >= 5) { const big = slugs.sort((a, b) => b.length - a.length)[0]; if (big) slugCom0 = truthCom(big.map((i) => U[i])); }
    const grow = U.filter((u) => u.m.stage === 3);
    if (grow.length / n > maxGrow) maxGrow = grow.length / n;
    if (!marks.grow && grow.length) {
      marks.grow = t;
      const body = comps((u) => u.m.stage === 2 || u.m.stage === 3).find((c) => c.some((i) => U[i].m.stage === 3)) || [];
      const bc = truthCom(body.map((i) => U[i]));
      growCount = body.length;
      arrival = Math.hypot(bc.x - L.x, bc.y - L.y);
      frontDist = Math.min(...body.map((i) => Math.hypot(U[i].x - L.x, U[i].y - L.y)));
    }
    if (!marks.spore && U.some((u) => u.m.stage === 4)) marks.spore = t;
  });
  const migSpeed = marks.grow && slugCom0 ? (Math.hypot(slugCom0.x - L.x, slugCom0.y - L.y) - arrival) / Math.max(1, marks.grow - marks.slug - 5) / sim.P.v : null;
  const arrived = frontDist !== null && frontDist <= sim.P.siteR, culminatedFrac = everGrow.size / n, joinedFrac = everSlug.size / n;
  return {
    n, seed, cond, T, tPace: marks.pace ?? null, tSlug: marks.slug ?? null, tGrow: marks.grow ?? null, tSpore: marks.spore ?? null,
    arrival, frontDist, arrived, bodySize: growCount, bodyFrac: growCount / n, maxGrowFrac: maxGrow, culminatedFrac, maxSlugs, joinedFrac,
    retention: everSlug.size ? everGrow.size / everSlug.size : 0, bytesPerS: sim.U.reduce((a, u) => a + u.m.bytes, 0) / n / T, bytesSlug: slugRobotS ? slugBytes / slugRobotS : null, stalkFrac: everDisp.size ? everStalk.size / everDisp.size : null, nDisp: everDisp.size, migSpeed, jumps, blockedJumps: sim.U.reduce((a, u) => a + (u.m.blocked || 0), 0),
    success: !!(arrived && culminatedFrac >= 0.5),
  };
}
