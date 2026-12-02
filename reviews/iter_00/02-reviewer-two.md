# Reviewer 2 — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"

**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

## Summary

Simulated disk robots run a scripted five-stage cycle: feed, starve and relay acoustic clicks, stream into a mound, crawl toward a lamp as a "slug", then culminate and disperse. Each robot keeps a private map of its body, built from compass-tagged contact lists gossiped between touching robots and placed by BFS plus four Gauss–Seidel sweeps. The paper claims three things: (i) a sensing contract enforced in code; (ii) own-map slugs that move "as fast as" an oracle's; (iii) a hop-count law for the message rate. Full cycles succeed in 55% of runs on own maps and 70% with the oracle. Nothing has been built.

The revision fixes the global reads I listed against v1, and I checked that it does. The problem is what is left once the shortcuts are gone. The headline metric cannot tell good maps from broken ones. The "law" is mostly 1/T. The oracle comparison changes two variables at once. The novelty claim is "the combination", and it is made without citing the closest touch-based precedent.

## Strengths

- The contract test is real. `node experiments/test_contract.mjs` passes, and its negative control throws. I grepped the brain block (`sims/v4-relay-cycle.html:119–272`): it reads only behaviour constants from `P` and never `P.n`. Every v1 leak I listed is gone.
- The committed results reproduce. I re-ran 10 seeds of the N = 50 own-map cycle, and `culminatedFrac` matched `cycle_outcomes.json` exactly on every seed.
- Slug speed survives several hostile perturbations (details in W1). I concede this, though W1 explains why it proves less than it seems.
- The limitations section is candid.

## Weaknesses

1. **[critical] The "maps steer as well as an oracle" result uses a metric that cannot detect bad maps.** Table 2 compares speeds, computed in `jobs.mjs:55–61` as the displacement of the true COM of *all N robots*, fragments included. I re-ran the preformed N = 50 slug (`/tmp/scratch-reviewer2/probe.mjs`; 3–5 seeds per row, 50 s, same protocol):

   | Condition | Speed / wheel | COM error (r) | Largest body (share of N) |
   | --- | --- | --- | --- |
   | Default (own maps) | 0.209 | 0.99 | 0.94 |
   | 20% pairing error | 0.218–0.240 | 3.80 | 0.87 |
   | Compass drift 5°/√s | 0.214–0.237 | 2.13 | 0.91 |
   | Entry lifetime 0.25 s (maps nearly empty) | 0.176–0.241 | 2.97 | **0.45** |
   | 0.25 Hz messages | **0.308–0.343** | 3.56 | 0.65 |

   With maps 3–4× worse, the swarm still moves "as fast as an oracle". When the slug falls apart into fragments that each chase the lamp, it moves *faster*. This is the same pathology I raised against v1's "every run completed": broken communication scores better. The abstract's and conclusion's central sentence (tex l.51, l.350) rests on this table. All the table shows is that every robot can see the lamp.

2. **[critical] The goal signal is a global beacon, and its intensity encodes distance.** `observe()` (l.361) gives every robot a lamp bearing from anywhere in the arena: 10° noise, no range limit. It also gives intensity `1/(1+(d/siteR)^4)`, a monotone function of true distance to the goal. So the steering direction comes from an external broadcast, not from the maps. "At-site" (`I ≥ 0.5`) means exactly d ≤ siteR, give or take 3% noise. The life-cycle arrival test (`jobs.mjs:152,159`: the front robot within siteR) is therefore nearly tautological for own maps. Culmination is triggered by a map entry flagged by a robot that is itself inside the disc. The committed data show it: `\failNoArrOnlyOwn` = 0. Arrival, the half of the "metric that can fail" that measures navigation, essentially cannot fail on own maps. Only the recruitment half can.

3. **[major] Sensing is touch-first, but messaging is not touch-limited at the channel level.**
   - Gossip goes to `u.nb` (l.385), the *true* geometric neighbours. Delivery ignores the touch threshold `tthr` and is never affected by `pairerr`. Pairing error corrupts only the IDs *written inside* entries. It never misroutes a message, yet misrouting is exactly the failure that radio pairing (DESIGN.md:154) would cause.
   - Wrong IDs are drawn uniformly from `0..N−1` (l.358). The paper's reason why "maps stay complete" (tex l.261) is "a wrong ID usually names another member of the same body", which is an artefact of drawing from the global ID set.
   - The abstract, README:7 and conclusion (l.350) still say the robots' "only shared medium is physical contact". The relay is an acoustic broadcast heard 15 r away, which is a shared medium by definition. The recommended message channel is ESP-NOW radio, another shared medium. No airtime, contention or collisions are modelled. At the default settings the paper reports 10.8 kB/s per robot (`\bytesDefault`); a 50-robot mound in one radio cell then needs roughly 0.5 MB/s, which is my arithmetic and was not simulated. DESIGN.md:148 calls this "well within ESP-NOW's throughput" without measuring anything.

4. **[major] The oracle comparison changes two variables.** With the oracle on, the brain replaces the COM *and* the arrival rule: `obs.oracle.site < P.siteR` (true COM within 5 r of the lamp) instead of map-based arrival within 4 r (l.251). The oracle also switches off the lost-robot exit (l.243, `!obs.oracle`). The 70% vs 55% comparison and the front distances (0.8 vs 3.4 r) are therefore not a test of maps against truth. Sec. 7 even attributes the front difference to the rule ("by design"), which concedes the confound.

5. **[major] The statistics are presented in their weakest form, and a trend is read from noise.**
   - Both arms share seeds, and trajectories are identical until stage 2, so the design is paired. Pairing the committed rows gives 21 both-succeed, **7 oracle-only, 1 own-only** and 11 neither. An exact McNemar test gives p ≈ 0.07. The paper instead uses unpaired CIs to call the gap "within the noise". That phrasing invites the reader to treat the arms as equivalent; the better analysis is close to rejecting that.
   - "Success falls with swarm size, from 70% at N = 35 to 40% at N = 80" (l.294) compares 7/10 with 4/10 (Fisher p ≈ 0.37, by hand). It also starts at N = 35 rather than at N = 20, which is 60%.
   - The scaling sweep uses 5 seeds.

6. **[major] The "hop-count law" is mostly a 1/T law.** I took Table 5's nine points and fitted free exponents: knee ∝ h^0.54 T^−1.09. The data say √h, not h. A law with no h term at all, f* ∝ 1/T, gives R² = 0.83 against the paper's 0.89. The (1−p) factor is never tested, because loss stays fixed at 10% throughout the scaling sweep (`run_sweeps.mjs:35`). The fitted constant (0.79) is admitted to be fitted. "Follows a hop-count law" (abstract) overstates what nine points show.

7. **[major] It does not scale, and the outcomes are evaluated in a truncated cycle.**
   - At N = 120, the slider maximum, I ran 5 seeds per arm. Both own maps and oracle succeeded in 1/5, with 2.8–3.2 slugs per run and 30–34% of robots culminating. Success already falls from 60–80% at N ≤ 35 (Table 4). The paper's "scaling past 100" open question is in fact a failure.
   - Every outcome run starts already starving (`jobs.mjs:119`, `food0: 0`), so the starvation trigger the title advertises is never in the evaluation. I re-ran with 3 food patches: 4/10 succeed at N = 50, so the trigger works, but the paper does not report it.
   - In the median own-map success, the culminating body is about 15–18 of 50 robots. The "slug" that reaches the light is a third of the swarm.

8. **[major] The novelty claim is "the combination", and the nearest neighbours are missing.** The "What is new" paragraph (l.87) concedes that every ingredient has precedent. Missing are (all from memory, not checked here):
   - **BEECLUST** (Schmickl et al., "Get in touch: cooperative decision making based on robot-to-robot collisions", 2009). Collision-triggered aggregation is the closest precedent to a touch-first aggregating swarm, and it is not cited.
   - **Pulse-coupled oscillators** and firefly synchronisation in robot swarms (Mirollo & Strogatz 1990; Christensen, O'Grady & Dorigo 2009). The click relay, refractory period and pacemaker entrainment are this class of model.
   - **Cooperative and multi-robot relative localisation** (e.g. Roumeliotis & Bekey 2002), and distributed centroid estimation from relative measurements (Aragüés et al., around 2012). Estimating a body's centroid from relative measurements is a known distributed-estimation problem. Here it is solved by flooding all entries, at O(N) state per robot and O(N²) traffic.
   - Prior *Dictyostelium*-inspired swarm aggregation or wave-relay work. The brief asks for it; the paper cites only biology.

   The paper also admits that the map step was "written from first principles before finding the localization literature" and is "a stripped-down cousin" of it. Once those neighbours are added, what is left of the delta is the choice to gate gossip by contact, and W3 shows the simulator does not model that gate faithfully.

9. **[minor] Other points.**
   - Fig. 2, the only shape and tail-lag result, still comes from the v1 simulator: oracle COM, unicycle, 0.35 r skin. In v4 at N = 50 the slug is nearly round: L/W 1.39, head/tail 1.34.
   - Own-map L/W at N = 10 is 3.84 ± 1.52, which reads as fragmentation more than "elongation".
   - "Culminated" (`everGrow`) counts robots that adopted stage 3 by rumour (l.205, any κ with stage ≥ 2), not only robots at the lamp.
   - Some "migrations" last 5.5 s between slug onset and culmination (min over committed own-map runs).

## Requests for the next version

1. Replace whole-swarm COM speed with metrics that fail when maps fail: largest-body share, its own speed, time to break-up, and the map-error–to–outcome curve. Add a "no map" control, such as local-contacts-only COM. (W1)
2. Give the lamp a finite range and occlusion. Add a control in which the head direction comes from gossip rather than from each robot's own light sensor. (W2)
3. Let pairing error misroute deliveries, draw wrong IDs from robots nearby, and model radio airtime and collisions, or else drop "only shared medium is physical contact". (W3)
4. Use the same arrival rule in both arms, and run a COM-only oracle. (W4)
5. Report paired tests with effect sizes, use at least 30 seeds per N for trend claims, and run the cycle at N ≥ 120 with food present. (W5, W7)
6. Fit free exponents and vary the loss p in the scaling sweep. (W6)
7. Add BEECLUST, pulse-coupled oscillators, cooperative localisation, distributed centroid estimation and *Dictyostelium*-inspired robotics, and restate the delta. (W8)

## Questions for the authors

1. If 0.25 Hz messaging gives a faster slug than 5 Hz, in what sense does Table 2 support "maps steer as well as an oracle"?
2. With the lamp bearing available to every robot, what decision does the map actually change? Is it anything other than the COM correction and the culmination trigger?
3. Why does the oracle arm also change the arrival rule and the lost-robot exit?
4. What packet rate and airtime does a 50-robot mound need on one ESP-NOW channel?
5. Why were the outcome runs started with `food0 = 0`?

## Why this should not be accepted

1. **The central claim is untested (W1).** The speed metric is insensitive to map quality. Broken maps score the same, and a fragmenting swarm scores higher.
2. **Navigation comes from a global beacon (W2).** Every robot reads the goal bearing, and intensity gives its range. Arrival is near-tautological for own maps.
3. **The contract holds at the code level but not at the channel level (W3).** Message routing uses true adjacency. Two broadcast media are used while the paper claims contact is the only shared medium.
4. **The oracle comparison is confounded and statistically mis-framed (W4, W5).** The paired data lean toward the oracle (7 to 1 discordant pairs).
5. **The law is mostly 1/T (W6).** h enters as roughly √h, and the loss term is untested.
6. **The novelty is a combination that omits its closest precedents (W8).** BEECLUST and pulse-coupled oscillators are both missing.
7. **The system does not scale (W7).** At N = 120 one run in five succeeds with either COM source, there is still no task, and nothing has been built.

## What it would take to change my mind

- A map-sensitive outcome metric, on which own maps sit near the oracle *and* clearly above a no-map control. Pairing error and slow messages must visibly degrade it.
- A range-limited, occludable lamp, with migration still succeeding because the maps carry the heading.
- Gossip routing that respects pairing error and models radio contention, with headline results that still hold.
- A paired oracle comparison (same arrival rule) at at least 30 seeds per N, including N ≥ 120.
- A related-work section that names BEECLUST, pulse-coupled oscillators and cooperative or centroid localisation, and a delta that survives them.

*Commands run:* `node experiments/test_contract.mjs` (all pass). Slug probes used `/tmp/scratch-reviewer2/probe.mjs slug <seed> 50 <params>` on a patched scratch copy, which added `occl`, `pairloc` and `ybias` switches. A static compass bias of 10–20°, light occlusion of interior robots and local pairing error all left speed unchanged (0.215–0.229). The cycle probes were 10 seeds × {default, food0 = 3, ybias = 15, occl} at N = 50, plus 5 seeds × {own, oracle} at N = 120. The paired and McNemar analysis and the exponent fit are Python on the committed JSON and Table 5. External citations in W8 are from memory and unverified (no network).

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 5 | Code-level contract is genuine and results survive bias/occlusion probes, but the headline speed metric is blind to broken maps, the lamp is a global ranged beacon, gossip routes on true adjacency, and the oracle arm changes two variables. |
| R2 | Novelty and positioning | 4 | Delta is "the combination"; BEECLUST, pulse-coupled oscillators, cooperative/centroid localization and Dicty-inspired robotics are uncited, and the map step is admittedly a stripped-down known estimator. |
