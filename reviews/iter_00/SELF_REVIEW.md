# Self-review: Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle

*December 2, 2026 · Claude Opus 5.5 reviewers, no memory of the project*

## How this review was made

Each review was written by a separate instance of Claude Opus 5.5 started fresh, with no memory of building this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in parallel on a read-only snapshot of the whole repository at commit c38a5f0 (paper, simulations, experiments, hardware, site), following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute.

Per-review files are in this folder; the page version is at https://corellialab.github.io/slugbot_recursive/review.html. The process is described in [`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md).

## Summary

| # | Reviewer | Role | Recommendation | Confidence |
| --- | --- | --- | --- | --- |
| 1 | The Advisor | Lab PI | Major revision | 4 / 5 |
| 2 | Reviewer 2 | Hostile expert | Reject | 4 / 5 |
| 3 | The Champion | Ally reviewer | Major revision | 4 / 5 |
| 4 | The Builder | Industry engineer | Major revision | 4 / 5 |
| 5 | The Naturalist | Subject-matter expert (Dictyostelium biologist) | Major revision | 4 / 5 |
| 6 | The Postdoc | Meta-reviewer | Major revision | 4 / 5 |

---

## 1. The Advisor (Lab PI)

*Settles for nothing but the best; red-marks everything to build an exceptional researcher.*

**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

### Summary

v2 rebuilds the v1 perspective after a six-agent self-review. All robot logic now sits in a closed `makeBrain()` that a test runs in an empty VM context. Aggregation is triggered by starvation and spread by an excitable acoustic relay. Slug onset no longer uses N. Robots build their maps by gossip over contacts only. The paper makes four quantitative claims: own-map slugs move as fast as oracle slugs (Table 2), map quality degrades with pairing error (Fig. 4), the message rate the maps need follows a hop-count law (Eq. 5, Fig. 5), and life cycles succeed 55% of the time against 70% for the oracle (Sec. 7).

I checked the response against the code and reran parts of it. The contract test passes: `node experiments/test_contract.mjs` reports all 10 checks PASS. One life-cycle job (`v4cycle` with N=20, seed 11) reproduces its committed row byte for byte. The engineering standard is now high. The problem has moved from the code to the inference. Several headline sentences are stronger than the committed data, and in two places the data you already have contradict them once they are analysed properly.

### Strengths

Keep all of these.

- **The contract is real code, not wording.** It has a negative control (`test_contract.mjs:76-86`), checks bit-identical replay over two seeds, and sits on an `observe()`/`makeBrain()`/`step()` split. This is the right answer to the v1 critique.
- **Every number is a macro.** `paper/generated/numbers.tex` comes from `plot.py`, which comes from JSON. I found no hand-typed result.
- **Most of the hedging is honest and well placed.** Sec. 6.4 says "the constant is fitted, not derived" and names where the law misses. Sec. 7 says the oracle's lead is "within the noise". Sec. 4 flags the slug shape as reversed. The limitations section admits there is no task.
- **The outcome metric can now fail, and it does.** The no-relay control collapses to 5%. That is a control with teeth.
- **The pairing-error sweep turns a vague hardware worry into a number.** The "even 1% matters" claim holds up: COM error is 0.99 ± 0.07 r at 0% and 1.37 ± 0.04 r at 1% (my CI from `maps_vs_comms.json`, n=10).
- **Table 2 reports where own maps lose** (elongation at N ≤ 20) rather than hiding it.

### Weaknesses

1. **[critical] "Only shared medium is physical contact" is false as written.** It appears in the abstract (`slugbot.tex:51`) and the conclusion's first sentence (`:350`). Aggregation runs on a 15 r acoustic broadcast relay (`:170`, Table 1), and the slug steers by a lamp bearing available anywhere in the arena (`v4-relay-cycle.html:361`). Sound is a shared medium, and recruitment depends on it entirely: no relay gives 5% success. The title says "touch-first" correctly; the opening and closing sentences undo it. *Standard:* "whose *maps* are built only from contact", or "touch-first", used everywhere.

2. **[critical] The oracle comparison is not a single-variable ablation, and the life-cycle claim "not the maps" ignores the paired data.**
   - The oracle arm changes at least three things:
     - the COM and size source;
     - the culmination test: `obs.oracle.site<P.siteR` against at-site robot within `arrive` of map COM (brain line 133 of the BRAIN block, `v4-relay-cycle.html:251`);
     - the "lost" abandonment rule, which is disabled under the oracle (`&&!obs.oracle`, brain line 125).
   - Every condition shares seeds (`run_sweeps.mjs:37`), so the design is paired, yet the analysis is unpaired.
   - Paired, own maps against oracle on success has discordant pairs 7 vs 1. My exact McNemar p ≈ 0.07, not obviously "within the noise".
   - On culminated share, the paired difference is **−9.7 points (95% CI −15.1 to −4.3)**, computed from `cycle_outcomes.json` over 40 pairs. Own maps bring measurably fewer robots to culmination than the oracle.
   - Sec. 7's "it is not the maps" (`:296`) and the conclusion's "not the maps" (`:350`) are therefore not supported. Recruitment is the larger loss (joined is about 64% in both arms), but the maps cost about 10 points on their own.
   - *Standard:* make the oracle swap exactly one thing, the COM and size, with the same culmination rule. Report paired differences with CIs, and say how much of the gap the maps cause.

3. **[major] The success threshold is a knife edge for own maps.**
   - Own-map slugs stop at the disc edge by design (`:298`). Of the 37 own-map front distances, 14 lie between 4.6 and 5.06 r against a cut-off of 5 r.
   - When I re-scored the committed rows, own-map successes go 17, 22, 22 at disc radii 4.5, 5.0 and 5.5 r. The oracle's stay at 28 throughout.
   - For 0.5 Hz messages they go **3 → 18** between 4.5 and 5.0 r. So the sentence "the slow-message deficit is within the noise" (`:294`) holds only because of where the line was drawn.
   - At a culminated cut-off of 0.4, own maps score 25 against the oracle's 34.
   - *Standard:* a sensitivity panel over both thresholds, or a continuous outcome (front distance, culminated share) as the primary endpoint. Use a success definition the two arms meet on equal terms.

4. **[major] The "hop-count law" is supported in T, not in h.**
   - I fitted log(knee) on log h and log T using `tab_scaling.tex`. The result is knee ∝ h^0.54 T^−1.09.
   - The T dependence is confirmed. The h dependence is about a square root, not linear. A 1/T-only model already gives a centered R² of 0.83, against 0.89 for the full law, so h adds little.
   - The measured/predicted ratios fall steadily with N: 1.27, 1.06, 0.97 / 0.88, 0.79, 0.77 / 0.72, 0.67, 0.67. That is a systematic misfit, not scatter around 0.79.
   - The (1−p) term is never varied: loss is fixed at 10% (`run_sweeps.mjs:35`, `jobs.mjs:104`).
   - Knees are interpolated from mean curves with 5 seeds and carry no CI (`plot.py:192-217`).
   - Yet the abstract (`:51`) and README:18 call it a "tested hop-count law".
   - *Standard:* "the needed rate scales as 1/T; its growth with hop distance is sublinear (exponent ≈ 0.5), and the (1−p) factor is untested". Add a loss sweep, bootstrap CIs on each knee, and 10 seeds.

5. **[major] A per-N trend is read from noise.**
   - The text says "Success falls with swarm size, from 70% at N=35 to 40% at N=80" (`:294`). Each cell is 10 runs, so its binomial 95% CI is roughly ±30 points.
   - The trend is not monotone (N=20 gives 60%). The 0.5 Hz arm reads 70/20/70/20 across sizes, which shows how noisy these cells are.
   - *Standard:* delete the sentence, or fit a logistic regression on N with all 40 runs and report the slope's CI.

6. **[major] "A test… to prove it reads nothing else" (abstract) overstates what the test shows.**
   - The test proves free-variable closure of the brain. It does not prove channel honesty: `observe()` is outside the test.
   - Light intensity is a noiseless-shape function of range, I = 1/(1+(d/siteR)^4) with 3% noise (`v4-relay-cycle.html:361`). Together with the bearing, that is a lamp-relative position fix. Today the brain only thresholds it (brain line 82), but nothing in the test stops that.
   - The brain also reads `P.siteR`, a world property, in the oracle branch.
   - *Standard:* "shows the decision function reads only its observation", plus a channel audit table that says what information each field carries.

7. **[major] The pairing-error experiment flatters itself by design.**
   - "A wrong ID usually names another member of the same body" (`:261`). In the preformed-slug sweep every robot is in the body, and wrong IDs are drawn from all of `U` (`v4-relay-cycle.html:358`). Completeness under pairing error therefore cannot fall.
   - In a real life cycle about 36% of robots are outside any slug.
   - The "1% budget" is set on map error, not on outcomes. `jobs.mjs:122` already has a `pairerr` cycle condition that was never swept.
   - *Standard:* run `pairerr` ∈ {1, 5}% in the life cycle, report success and culminated share, and set the hardware budget from those.

8. **[minor] Sec. 4 leads with a superseded simulator.** Fig. 2 and its numbers come from v1 (true COM, unicycle robots, 0.35 r skin). Lead with Table 2, which is the v4 evidence, and move Fig. 2 to a comparison role.

9. **[minor] "Speeds agree within their CIs" at N=10 is borderline.** The values are 0.349 ± 0.022 and 0.378 ± 0.018 (`tab_slug4.tex`). RESPONSE.md says "at N = 10 speed agrees". With paired seeds, report the paired difference.

10. **[minor] Related work misses the obvious neighbours.** The `refs.bib` has 27 entries. A grep for BEECLUST, Schmickl, Mirollo, Strogatz, Roumeliotis and Garnier finds nothing. The obvious neighbours are:
    - BEECLUST cue-based aggregation;
    - pulse-coupled oscillators and firefly synchronization (Mirollo & Strogatz 1990, from memory), which the relay and pacemaker entrainment directly echo;
    - cooperative localization in multi-robot teams (Roumeliotis & Bekey 2002, from memory);
    - cockroach-inspired aggregation (Garnier et al., from memory).

    None of these is cited. The "What is new" paragraph (`:87`) should state the delta against each.

### Requests for the next version

1. Make the oracle arm a one-variable swap. Re-run `cycle` and report paired differences (success via McNemar, culminated share via paired CI).
2. Add a threshold-sensitivity figure for success (disc radius × culminated fraction) and make a continuous outcome primary.
3. Rewrite the abstract and conclusion: remove "only shared medium", "prove" and "tested hop-count law", and remove "not the maps" unless item 1 supports it.
4. Extend the scaling sweep: vary p, use 10 seeds, add bootstrap CIs on knees, and fit the h exponent directly.
5. Run a life-cycle pairing-error sweep and set the hardware number from outcomes.
6. Remove the per-N trend sentence or model it properly.

### Questions for the authors

1. Why does the oracle arm also get a different culmination test and lose the abandonment rule? Which of the three differences explains the 7-vs-1 discordant pairs?
2. Was the 5 r success radius chosen before you saw own-map front distances clustering at 4.8–5.0 r?
3. With knee ∝ h^0.54, what would you now predict for N=200? Will you commit to that prediction before running it?
4. Does any brain path, now or planned, use `light.I` beyond a threshold?

### Red pen

- **Title.** Good, keep it. "Touch-first" is honest.
- **Abstract, `:51`.**
  - "only shared medium is physical contact" → "whose maps are built only from contact".
  - "to prove it reads nothing else" → "to check it reads only its observation".
  - "follows a hop-count law" → "scales inversely with message lifetime and sublinearly with hop distance".
  - "most failures come from recruitment, not maps": give both numbers (joined 64%, culminated gap ≈10 pts).
- **Introduction, `:68`.** "Maps that steer as well as an oracle" is true for speed in preformed slugs at N ≥ 20 only. Say exactly that.
- **Sec. 3, `:94`.** "If the function read the world's state, the empty context would throw". This is true for free variables only. Say so, and add the channel audit.
- **Sec. 4, `:145`.** Lead with v4. The v1 figure belongs in a "what the rules do in isolation" box.
- **Sec. 6.3, `:261`.** "wrong ID usually names another member of the same body" is a property of your experiment, not of the world. Either test it in a mixed swarm or delete it.
- **Sec. 6.4, `:280`.** "The form of Eq. 5 is consistent with the data" → "the 1/T dependence is; the h dependence is weaker than linear". The sentence about parallel paths is a good hypothesis. Test it: it predicts the h^0.5.
- **Sec. 7, `:294`.** "the oracle's lead… within the noise" is unpaired; pair it. Delete "Success falls with swarm size".
- **Sec. 7, `:296`.** "The failures have one main cause, and it is not the maps" → "The largest loss is recruitment; the maps cost a further ~10 points of culminated share."
- **Conclusion, `:350`.** The first sentence repeats the false "only shared medium" claim. The second sentence ("only about half the swarm comes along") is honest. Keep it.
- **Figures.**
  - Fig. 6's right panel is the most informative plot in the paper, and the dashed disc edge exposes the knife edge. Add the 4.5/5.5 r lines.
  - Fig. 5 needs per-knee error bars.
- **Code.** `plot.py:193-203`: `knee()` silently returns None if completeness is already ≥ 90% at 0.25 Hz. Log the dropped combinations rather than counting "combinations with a knee in range" after the fact.

### What would make me proud

- One headline claim, stated at exactly the strength of a paired, single-variable, threshold-robust comparison. For example: "contact-only maps cost X ± Y points of culmination relative to ground truth; recruitment costs Z."
- An empirical exponent for h with a mechanism (parallel paths) that you predicted before running N=200, and that the run confirms or refutes.
- A pairing-error budget derived from life-cycle outcomes, so that the hardware's first measurement has a pass/fail line.
- The candour you already show in Sec. 4 and Sec. 9 carried into the abstract.

You are close. The code now deserves a paper whose sentences are as disciplined as its test suite.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 5 | Body text hedges well, but the abstract and conclusion claim "only shared medium is contact", a "tested" h-law (data give h^0.54) and "not the maps" (paired culminated gap −9.7 pts, CI excludes 0). |
| A2 | Statistical and experimental rigor | 5 | 10 seeds and CIs throughout, but the paired seeds are unexploited, the oracle arm changes three things, success flips with a 0.5 r threshold shift, a per-N trend is read from n=10 cells, and the scaling knees have 5 seeds, no CIs and no p sweep. |

---

## 2. Reviewer 2 (Hostile expert)

*Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points.*

**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

### Summary

Simulated disk robots run a scripted five-stage cycle: feed, starve and relay acoustic clicks, stream into a mound, crawl toward a lamp as a "slug", then culminate and disperse. Each robot keeps a private map of its body, built from compass-tagged contact lists gossiped between touching robots and placed by BFS plus four Gauss–Seidel sweeps. The paper claims three things: (i) a sensing contract enforced in code; (ii) own-map slugs that move "as fast as" an oracle's; (iii) a hop-count law for the message rate. Full cycles succeed in 55% of runs on own maps and 70% with the oracle. Nothing has been built.

The revision fixes the global reads I listed against v1, and I checked that it does. The problem is what is left once the shortcuts are gone. The headline metric cannot tell good maps from broken ones. The "law" is mostly 1/T. The oracle comparison changes two variables at once. The novelty claim is "the combination", and it is made without citing the closest touch-based precedent.

### Strengths

- The contract test is real. `node experiments/test_contract.mjs` passes, and its negative control throws. I grepped the brain block (`sims/v4-relay-cycle.html:119–272`): it reads only behaviour constants from `P` and never `P.n`. Every v1 leak I listed is gone.
- The committed results reproduce. I re-ran 10 seeds of the N = 50 own-map cycle, and `culminatedFrac` matched `cycle_outcomes.json` exactly on every seed.
- Slug speed survives several hostile perturbations (details in W1). I concede this, though W1 explains why it proves less than it seems.
- The limitations section is candid.

### Weaknesses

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

### Requests for the next version

1. Replace whole-swarm COM speed with metrics that fail when maps fail: largest-body share, its own speed, time to break-up, and the map-error–to–outcome curve. Add a "no map" control, such as local-contacts-only COM. (W1)
2. Give the lamp a finite range and occlusion. Add a control in which the head direction comes from gossip rather than from each robot's own light sensor. (W2)
3. Let pairing error misroute deliveries, draw wrong IDs from robots nearby, and model radio airtime and collisions, or else drop "only shared medium is physical contact". (W3)
4. Use the same arrival rule in both arms, and run a COM-only oracle. (W4)
5. Report paired tests with effect sizes, use at least 30 seeds per N for trend claims, and run the cycle at N ≥ 120 with food present. (W5, W7)
6. Fit free exponents and vary the loss p in the scaling sweep. (W6)
7. Add BEECLUST, pulse-coupled oscillators, cooperative localisation, distributed centroid estimation and *Dictyostelium*-inspired robotics, and restate the delta. (W8)

### Questions for the authors

1. If 0.25 Hz messaging gives a faster slug than 5 Hz, in what sense does Table 2 support "maps steer as well as an oracle"?
2. With the lamp bearing available to every robot, what decision does the map actually change? Is it anything other than the COM correction and the culmination trigger?
3. Why does the oracle arm also change the arrival rule and the lost-robot exit?
4. What packet rate and airtime does a 50-robot mound need on one ESP-NOW channel?
5. Why were the outcome runs started with `food0 = 0`?

### Why this should not be accepted

1. **The central claim is untested (W1).** The speed metric is insensitive to map quality. Broken maps score the same, and a fragmenting swarm scores higher.
2. **Navigation comes from a global beacon (W2).** Every robot reads the goal bearing, and intensity gives its range. Arrival is near-tautological for own maps.
3. **The contract holds at the code level but not at the channel level (W3).** Message routing uses true adjacency. Two broadcast media are used while the paper claims contact is the only shared medium.
4. **The oracle comparison is confounded and statistically mis-framed (W4, W5).** The paired data lean toward the oracle (7 to 1 discordant pairs).
5. **The law is mostly 1/T (W6).** h enters as roughly √h, and the loss term is untested.
6. **The novelty is a combination that omits its closest precedents (W8).** BEECLUST and pulse-coupled oscillators are both missing.
7. **The system does not scale (W7).** At N = 120 one run in five succeeds with either COM source, there is still no task, and nothing has been built.

### What it would take to change my mind

- A map-sensitive outcome metric, on which own maps sit near the oracle *and* clearly above a no-map control. Pairing error and slow messages must visibly degrade it.
- A range-limited, occludable lamp, with migration still succeeding because the maps carry the heading.
- Gossip routing that respects pairing error and models radio contention, with headline results that still hold.
- A paired oracle comparison (same arrival rule) at at least 30 seeds per N, including N ≥ 120.
- A related-work section that names BEECLUST, pulse-coupled oscillators and cooperative or centroid localisation, and a delta that survives them.

*Commands run:* `node experiments/test_contract.mjs` (all pass). Slug probes used `/tmp/scratch-reviewer2/probe.mjs slug <seed> 50 <params>` on a patched scratch copy, which added `occl`, `pairloc` and `ybias` switches. A static compass bias of 10–20°, light occlusion of interior robots and local pairing error all left speed unchanged (0.215–0.229). The cycle probes were 10 seeds × {default, food0 = 3, ybias = 15, occl} at N = 50, plus 5 seeds × {own, oracle} at N = 120. The paired and McNemar analysis and the exponent fit are Python on the committed JSON and Table 5. External citations in W8 are from memory and unverified (no network).

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 5 | Code-level contract is genuine and results survive bias/occlusion probes, but the headline speed metric is blind to broken maps, the lamp is a global ranged beacon, gossip routes on true adjacency, and the oracle arm changes two variables. |
| R2 | Novelty and positioning | 4 | Delta is "the combination"; BEECLUST, pulse-coupled oscillators, cooperative/centroid localization and Dicty-inspired robotics are uncited, and the map step is admittedly a stripped-down known estimator. |

---

## 3. The Champion (Ally reviewer)

*Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review.*

**Reviewer:** The Champion · **Recommendation:** Major revision · **Confidence:** 4 / 5

### Summary

The submission is a perspective plus a complete, runnable research repository. Disk robots share information only through physical contact, plus a few named auxiliary channels (Table 1). Using these, they reproduce the *Dictyostelium* life cycle in the organism's order: feed, starve, an excitable click relay with refractoriness and first-pacemaker entrainment, streaming, a mound, a slug that migrates to a lamp, and a crude stalk/spore split. The technical core is in Sec. 6. Each robot builds a private map of the body it belongs to, using contact-list entries that are gossiped only between touching neighbours in a shared compass frame and laid out by BFS plus Gauss–Seidel relaxation. That map steers the slug. The headline claims are these. Own-map slugs move as fast as oracle slugs (0.214 vs 0.207 of wheel speed at N=50, Table 2). The message rate the maps need follows f* ≈ h/(2T(1−p)) (Sec. 6.4). The full cycle succeeds in 55% of runs on own maps, 70% with the oracle and 5% without relay, and recruitment rather than mapping is the main failure mode (Sec. 7).

I checked the following. `node experiments/test_contract.mjs` passes, including its negative control. `python3 experiments/plot.py` run on a copy regenerates `paper/generated/` byte for byte (`diff -r` is empty). I also re-analysed `experiments/results/cycle_outcomes.json` and the scaling table (details below).

### Strengths

1. **A real, transferable primitive sits inside the biology.** The paper underplays its own result. The interesting result is not "a robot slime mold". It is this: *a robot can estimate its own body (membership, size, centroid) from link-state gossip carried only over physical contacts, and that estimate is good enough to close a collective-locomotion loop.* Any physically connected collective needs that capability: swarm-bots, modular robots, robots pushing an object together, robot crowds in GPS-denied rubble. In such a collective, "which body am I part of, and where is its middle?" has no line-of-sight answer. The paper also gives the three engineering numbers a builder needs: a rate budget (Fig. 5), a loss tolerance (99% complete at 60% loss, Sec. 6.3) and a pairing-error budget (COM error 0.99→1.37→2.65 r at 0/1/5%, Sec. 6.3). People would cite that combination.
2. **The sensing contract is enforced, not just asserted.** Running `makeBrain()` in an empty JS context with a bit-for-bit replay and a failing negative control (`experiments/test_contract.mjs`; my run printed "all contract checks passed") is a methodological contribution in its own right. ANTS/DARS reviewers routinely suspect hidden global information in swarm simulations. Few papers can rule it out this cleanly, and this one deserves credit for it.
3. **The metrics can fail, and they do.** The success criterion (front in lit disc **and** ≥ half the swarm culminates) gives a no-relay ablation that collapses: 5% success against 55%. In paired seeds, own maps succeed where no-relay fails in 21 runs, and the reverse happens once. The relay is shown to *do work*, which is rarer than it should be in bio-inspired robotics.
4. **Unusually honest framing.** The reversed slug shape, braking interior robots, the gestural stalk and the absent task are all stated in the main text (Sec. 4, Table 3, Sec. 9). The diagnosis that failures come from recruitment rather than maps is supported: joined share is 64% under both own maps and oracle (`tab_cycle.tex`).
5. **Full numeric provenance.** Every in-text number is a macro generated from committed JSON. As shown above, I regenerated it exactly.

### Weaknesses

1. **[major] The one-sentence claim "maps steer as well as an oracle" is true only in the narrow setting, but the abstract and conclusion state it broadly.** The claim holds for *speed* of preformed slugs at N=20 and 50 (Table 2). It does not hold for shape at N=10–20 (L/W 3.84±1.52 vs 2.00±0.21 at N=10). In the full cycle it is contradicted by two pieces of evidence. First, own-map fronts stop 3.4 r from the lamp against 0.8 r for the oracle (`\frontOwn`, `\frontOracle`; Fig. 6 right shows no overlap at all). Second, in a **paired** analysis (the arms share `(n, seed)`), oracle-only successes outnumber own-map-only successes 7 to 1 over 40 pairs. I computed this from `cycle_outcomes.json`: exact McNemar p ≈ 0.07. Calling the gap "within the noise of 40 runs" (abstract; Sec. 7 ¶2) relies on unpaired CIs and undersells a consistent direction. The oracle also uses a *different arrival rule*, true distance to the lamp (`sims/v4-relay-cycle.html:251`, `:363`), so the life-cycle comparison mixes "map vs true COM" with "map-based vs true arrival test". The paper half-says this ("by design", Fig. 6 caption). It should say it plainly and scope the claim.
2. **[major] The hop-count "law" is mostly a 1/T law; the h dependence is sublinear.** I fitted log knee = α log h + β log T to the nine rows of `tab_scaling.tex` and got α = 0.54, β = −1.09, with log-space R² = 0.998. A T-only model already gives R² = 0.87, and the paper's through-origin linear fit gives centred R² = 0.89. So the data say knee ∝ h^0.5/T, not h/T. The paper's own explanation (parallel paths; 90% completeness does not need the farthest robot, Sec. 6.4) predicts exactly this, so the honest finding is *more interesting* than the claimed one: gossip over a 2-D contact graph needs a rate that grows roughly as √h ≈ N^¼, not linearly in diameter. Calling it a law "consistent with the data" with a fitted 0.79 constant hides the most citable result in the section.
3. **[major] There is no "no-map" control, so the reader cannot tell whether the map is necessary.** An edge robot already gets a crude inward direction from which of its sectors are touched, and a size proxy from its contact count. If a purely local estimator steers the slug nearly as well, the map is decoration. If it fails, the map is the contribution. The harness has `oracle` but no local-only mode (`experiments/jobs.mjs:51-63`, `sims/v4-relay-cycle.html:337` opts). This single ablation would do more for significance than anything else. I did not implement it, so I don't know how it would come out.
4. **[major] The narrative is a changelog, not a paper.** The title ("Slugbot v2"), the abstract ("This is version 2 of the perspective, rebuilt from a five-reviewer self-review"), Sec. 1 ¶3, the "v2:" bullets in Sec. 4.1, the v1/v2 columns of Table 3 and Appendix B all organise the paper around its revision history. An ANTS/DARS reader does not know v1 and should not need to. The paper also *leads* with its weakest evidence. The first results figure (Fig. 2) comes from the superseded v1 simulator (true COM, unicycle, thick skin), and the strongest result (Table 2, Fig. 4) does not appear until Sec. 6.2, page ~6.
5. **[minor] A per-N trend is read from 10-seed bars.** "Success falls with swarm size, from 70% at N=35 to 40% at N=80" (Sec. 7 ¶2) starts at the convenient point (N=20 is 60%) and compares two binomials with n=10, whose CIs overlap widely. The 0.5 Hz row (70/20/70/20%, `tab_cycle.tex`) shows how noisy these bars are. The fragmentation story (slugs formed 1.1→2.0) is better evidence than the success trend; lead with that.
6. **[minor] Figure details weaken the results figures.** In Fig. 6 (left), the legend covers the N=20–35 bars, and no-relay bars at N≥35 are zero-height and so invisible; say "0%" on the plot. The teaser's "Slug" and "Culminate" panels show two slugs with one left behind. That is actually good evidence for the fragmentation finding, but the caption doesn't mention it.
7. **[minor] The communication cost is buried.** 10.8 kB/s per robot at defaults (Sec. 6.3) is high for any touch channel. The knee result (≈0.9 Hz needed at N=50, T=4 s) suggests the default 5 Hz is ~5× over-provisioned. Report the cycle at a rate just above the knee, which turns a cost into a design result.

### Requests for the next version

- Scope the headline claim to what Table 2 shows. Report the paired own-vs-oracle comparison (discordant pairs, McNemar), and separate the arrival-rule confound by running an oracle-COM arm with the map-based arrival test.
- Refit the scaling law with free exponents and report knee ∝ h^α T^β with CIs on α, β. Rewrite Sec. 6.4 around the sublinear h dependence.
- Add a local-only (no gossip map) steering arm to Table 2 and to the life-cycle sweep.
- Restructure: a neutral title, an abstract that opens with the contact-gossip map, v1 history moved to an appendix or the repo, and Fig. 2 either regenerated in v4 or moved after the v4 results.
- Drop the size-trend sentence or support it with more seeds.

### Questions for the authors

1. With the oracle arm using the map-based arrival test, does the 7:1 discordance disappear? If it does, the "as well as an oracle" claim gets much stronger.
2. What does a local-only estimator (free-arc direction, contact count for size) achieve for speed and L/W at N = 20, 50?
3. Is the √h scaling robust at N = 200 (one T value would do)? That would test the parallel-paths explanation directly.
4. Does success change if the default rate is set at ~1.5× the measured knee rather than 5 Hz?

### The case for acceptance

The community has spent two decades on aggregation (BEECLUST, Gauci et al.) and on self-assembly with external or neighbour-ranging localization (Kilobots, from memory: Rubenstein et al. 2014). It has spent much less time on what a *physically connected* collective can know about itself without line of sight. This work offers a concrete, cheap and well-instrumented answer. Contact-only link-state gossip gives each robot a body map. That map is complete at 99% with 60% message loss and bends, but does not break, under compass drift and mis-paired contacts. It is good enough to steer a migrating body at the oracle's speed. The paper turns these findings into hardware budgets: a message-rate knee, bytes per second, and a pairing error of about 1% as the number to beat. The *Dictyostelium* life cycle gives the work a memorable, testable wrapper, and the no-relay ablation shows that one borrowed mechanism, excitable relay, measurably recruits the swarm. On top of that, the repository sets a standard of verifiability (an enforced sensing contract, byte-exact number regeneration) that I would like other swarm papers to copy. The core idea is good and unusual, and I want to see it published. As a Frontiers perspective it is close. For ANTS/DARS it needs the claims scoped and one more control.

### Fixes that get this over the line

1. **Reframe around the contribution (highest leverage, no new runs).** New one-sentence claim: *"Robots that exchange relative-position notes only through physical contact can each maintain a map of their own body that steers a migrating collective at oracle speed, and the gossip rate this needs scales as 1/T and sublinearly with body diameter."* Retitle accordingly, cut "v2" and the self-review history from the title, abstract and introduction, and put the life cycle second, as the demonstration.
2. **Run the paired analysis and fix the arrival-rule confound (≈ one sweep family).** Replace "within the noise" with the paired numbers. Add an oracle arm that uses map-based arrival, so that the own-vs-oracle difference isolates the map.
3. **Add the local-only control to Table 2 (≈ 60 short runs).** This is the experiment that shows the map matters.
4. **Refit Eq. 7 with free exponents (minutes, no new runs).** Report α ≈ 0.5, β ≈ −1. This makes the section stronger, not weaker.
5. **Move v1-simulator evidence out of the lead position.** Either regenerate Fig. 2 in v4 or move it after Sec. 6, and drop the N-trend sentence in Sec. 7.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 6 | A citable contact-gossip body map with rate/pairing budgets, but the headline "as well as an oracle" is over-broad, the scaling law is misstated, and no no-map control shows the map is needed. |
| C2 | Clarity and narrative | 6 | Clear, honest prose and fully generated figures, but the paper is organised as a v1→v2 changelog and leads with v1-simulator evidence, while the strongest result sits in Sec. 6. |

---

## 4. The Builder (Industry engineer)

*Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off.*

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about readiness for the real world, not whether the paper would pass academic review. I build small robots, firmware and cheap sensor boards. I skipped the math I couldn't follow and checked what I could run or count.*

### Summary

The pitch: 10–80 wheeled robots, about 200 mm across, with a Velostat bumper ring, an ESP32-S3, mecanum drive, two microphones, a compass and four light sensors. They go through a slime-mold life cycle (starve, click-relay aggregation, gossip maps, a slug crawling to a lamp, stalk and spores). Every decision goes through one sandboxed `makeBrain()`, and the hardware doc (`hardware/DESIGN.md`) plus BOM (`hardware/bom.csv`) say it can be built for $121 per robot (camera-assisted) or $164 (decentralized). Compared with v1, the hardware doc is much cleaner: pins, power, battery protection, encoders and tag size are all fixed. The simulation now models a pairing error, message loss, compass drift, clock skew and a thin skin. That is the right direction.

Nothing has been built or bench-tested, though. Three channels in the sim are still easier than the hardware will be: hearing while driving, radio airtime, and light direction. In a quick experiment, when I made robots deaf while moving, which is what DESIGN.md itself prescribes, the full life cycle went from 5/10 to 0/10 successes. Two physical-scale problems are also not stated anywhere: the floor area the sim's density implies, and how much hand-wiring 50 robots take.

### Strengths

1. **The BOM adds up and has sources.** I summed `bom.csv`: core lines come to $121.31 and decentralized extras to $42.76 ($164.07 total), matching DESIGN.md:3 and :163. Rows are marked estimate or quoted with a date (DESIGN.md:5).
2. **The pin plan is sane.** Touch mux on ADC1 (DESIGN.md:111) because ADC2 dies under Wi-Fi. Strapping, USB and PSRAM pins are avoided (:110). The RGB-LED pin difference between v1.0 and v1.1 DevKitC boards is handled (:109). Encoders stay in full quadrature thanks to the MCP23008 (:94). This is the kind of detail that saves a week.
3. **Battery safety is now taken seriously.** Protected packs or a 2S protection board, a firmware cutoff as a second layer, and a series switch (:75). Charging logistics are worked out (:76).
4. **Firmware architecture is right.** A pure behavior core ported from `makeBrain()`, with the observation struct as the firmware's input and replay tests (:120), plus a watchdog stop at 300 ms (:131). The sensing contract table (paper Table 1; AGENTS.md) is effectively an interface spec for the sensor drivers. Industry teams would recognise this as good practice.
5. **The sim has a named "number the hardware must hit".** Pairing error is swept (paper Sec. 6.3, Fig. 4) and turned into a target of about 1% (`slugbot.tex:261`). That is how you write a spec for a bench test.
6. **The comms budget is usable.** The hop-count knee says a 50-robot slug needs about 0.90 Hz of touch messages (`numbers.tex:33`, `\kneeFiftyFour`). The default of 5 Hz is therefore about 5× over-provisioned, which gives room on airtime (see W2).
7. **Run time fits the battery.** Committed `cycle_outcomes.json` gives mean time to spores of 125–210 s simulated (I computed it per condition). That is minutes, against an estimated 50–80 min of battery (DESIGN.md:71), so endurance is not the bottleneck.

### Weaknesses

1. **[critical] The sim hears clicks while driving; the hardware plan says it can't.** In `observe()` (`sims/v4-relay-cycle.html:359`), every robot within `hear` of a click gets a clean bearing, whatever its speed or rotation. DESIGN.md:114 and :177 say to "run click detection while the wheels are stopped or slow", because four N20 gearmotors sit a few centimetres from two MEMS mics. The brain never stops to listen, though: streaming robots drive at full `P.v` (brain lines in the stage-1 block, `r=[bx,by,P.v,0]`). I added one parameter in a scratch copy, so that `pulse=null` when the robot's last speed is above 0.05 r/s, and ran the committed `v4cycle` at N = 50 on the same 10 seeds:

   | Condition (N=50, 10 seeds) | Success | Joined a slug | Mean slug onset |
   | --- | --- | --- | --- |
   | Default (reproduces committed 5/10) | 5/10 | 0.62 | 69 s |
   | Deaf while moving | **0/10** | 0.30 | 371 s |

   The paper's headline life cycle depends on a hearing ability that the hardware document explicitly does not provide. The fix is probably a brain that pauses to listen (stop-and-go chemotaxis). That has to be designed and measured. It can't be assumed.
2. **[major] Radio airtime is not modelled, and "well within ESP-NOW's throughput" (DESIGN.md:148) counts one robot, not the swarm.** The sim delivers each message to touching neighbours only, with independent 10% loss per link (`v4-relay-cycle.html:385`). Its byte count is per neighbour, i.e. unicast (`m.bytes+=n*(...)` in the gossip block). In the hardware, every ESP-NOW frame from every robot shares one 2.4 GHz channel. At the default rate: 10.8 kB/s × 50 robots ≈ 540 kB/s ≈ 4.3 Mbit/s of payload on one channel. That is several times the ~1 Mbit/s default ESP-NOW PHY rate (from memory). Broadcasting once instead of unicasting divides this by the mean contact count (~4–5), which is still near 1 Mbit/s. Running at the 0.9 Hz knee, a higher PHY rate, and sending only changed entries would make it work. None of that is in the design, though, and the loss in the sim should grow with N and with simultaneous senders rather than being i.i.d. The radio pairing traffic (W4) adds load on top.
3. **[major] Light is a free compass to the goal.** `light.dir` is the true lamp bearing plus 10° Gaussian noise at *any* distance, and intensity is a clean 1/(1+(d/5)^4) (`v4-relay-cycle.html:361`). Four phototransistors on a cap 100 mm up (DESIGN.md:86, :143) won't give that. Room lighting swamps the signal at several metres, neighbours of the same height shade a low lamp inside a packed slug, and floor reflections fool it. Bearing noise needs to depend on SNR (distance, ambient), with occlusion by other robots, before the slug-to-lamp result can be called hardware-realistic.
4. **[major] Radio pairing at ~1% error has no mechanism.** The paper sets 1% as the target (`slugbot.tex:261`). My paired runs show why it matters: success goes from 5/10 at 0% to 4/10 at 1% and 2/10 at 5% (N = 50, same seeds; directional only at n = 10). The `pairerr` condition is coded in `jobs.mjs:122` but never run in the committed cycle sweep (`run_sweeps.mjs:37` lists only default/oracle/slowcomms/norelay), so the paper's life-cycle numbers all assume perfect pairing. The described mechanism, "I felt contact on sector k at time t" (DESIGN.md:154), matches contact *onsets*. In a mound, most contacts are persistent and many start together during aggregation, so onset matching is exactly where pairing gets ambiguous. Nobody has said how a persistent contact is re-confirmed. The active-handshake option (wiggle or blink) is the honest answer, but it costs time, and the sim doesn't charge for it.
5. **[major] The floor area isn't stated, and it's a gym.** `build()` uses 90 r² per robot (`v4-relay-cycle.html:345`). At r = 100 mm, N = 50 needs an 8.5 × 5.3 m arena and N = 80 needs 10.7 × 6.7 m. The camera arena in DESIGN.md:55 is 3.8 × 2.4 m, which holds only about **10** robots at sim density. The build plan says "twenty or more make a visibly teardrop-shaped slug" (:186). So the first demo either packs robots denser than the sim (untested) or needs a much bigger room, plus a camera that resolves a 60–80 mm tag over 8+ m. At ~4.4 mm/px that tag is under 20 px, which is the v1 tag-size problem again.
6. **[major] Zero bench data.** `skin`, `tnoise`, `tthr` and `brake` are all guesses (DESIGN.md:181). Mecanum "braked pushability" sets how a slug crawls (`brake:0.25`, `v4-relay-cycle.html:281`, used in the pushing loop at :391). Velostat drift over 1,000 bumps is unknown. This was Builder item 12 in the v1 review and is still "declined for now" (RESPONSE.md, plan item 12). A Velostat sector and a load cell is an afternoon's work and about $30.
7. **[major] A shared compass frame is assumed but not designed.** Every robot starts with `yb:0` (`v4-relay-cycle.html:348`), i.e. a perfectly shared North, and the maps depend on it (`slugbot.tex:240`). A BNO085 gives a shared frame only through its magnetometer. That sensor sits on a robot with four magnet-encoder N20 motors, next to other robots with the same, possibly over a rebar floor. Credit where due: I gave each robot a fixed random heading offset (σ = 15°) and the cycle still succeeded 5/10 (not seed-paired, because the patch shifts the RNG stream). So static offsets of that size look tolerable. Offsets that change as robots press together are untested, and DESIGN.md never asks for magnetometer calibration or says whether game-rotation-vector or rotation-vector mode is used.
8. **[minor] Hearing in a crowd.** The sim returns the bearing of the *nearest* click only (`:359`). In a wave, several neighbours click within the same 0.3 s delay window, and indoor reverberation from a piezo buzzer is long. With a two-mic baseline of ~150 mm, bearing resolution degrades badly off-axis. The constant `bnoise` of 10° is optimistic away from broadside.
9. **[minor] Assembly does not scale as specced.** "No custom PCB", one hand-wired protoboard per robot with two drivers, mux, expander, buck and dividers (DESIGN.md:85, :90). That's fine for three robots. For 50 it is a few hundred hours of soldering (my estimate) and a reliability problem: loose wires in robots that ram each other all day. The diagrams are still the v1 ones with the wrong pins (DESIGN.md:13, :94).
10. **[minor] Food "smell" has no hardware** (DESIGN.md:144). The cycle sweeps start starved (`food0: 0`, `jobs.mjs:119`), so this doesn't touch any headline number. The feeding stage is sim-only, and the paper should say so.

### Requests for the next version

1. A "listen while stopped" rule in the brain (stop, listen for a window, go), with the cycle sweep re-run under a deaf-while-moving sensor model. Make this the default once DESIGN.md:114 says so.
2. A shared-channel radio model: per-frame airtime, a PHY rate, and collision loss rising with the number of senders in range. Report aggregate bits/s for the swarm, not per robot. Set the default message rate near the measured knee.
3. Add `pairerr` (1%, 5%) to the committed cycle sweep (the condition already exists in `jobs.mjs:122`) and report it in Sec. 7.
4. A light sensor with distance- and ambient-dependent noise and occlusion by robots, or replace the lamp with a modulated IR beacon (see below) and model that.
5. State the floor area per N at r = 100 mm. Either test a denser arena or change the build plan's room and camera.
6. One bench sheet: force vs. ADC per sector, 1,000-bump drift, pushability of a braked mecanum robot, and click detection range and bearing error with motors running and stopped.
7. A carrier-PCB plan (even a two-layer board) before anyone builds more than five robots.

### Questions for the authors

1. How does radio pairing re-identify a contact that has persisted for 60 s? What exactly is matched?
2. Which BNO085 fusion mode gives the shared frame, and how is magnetometer distortion from the robot's own motors and from neighbours handled?
3. What lamp, at what height, in what ambient light, gives a 10° bearing at 8 m on four phototransistors?
4. With the knee at 0.9 Hz, why is the default 5 Hz?
5. Where will a 50-robot, 45 m² run happen, and what tracks it?

### Will it fly?

| Component | Verdict | Why |
| --- | --- | --- |
| Chassis, mecanum, N20s, DRV8833 | Yes | Standard parts with 4.7× speed headroom (DESIGN.md:17). Pushability is unknown. Small plastic-roller mecanum wheels slip and wear under constant shoving, so budget spares. |
| Velostat bumper ring | Probably, with work | Cheap, but drifts and creeps. The baseline-tracking plan is right. Keep the microswitch fallback ready; I'd start with it. |
| Power and battery | Yes | Budget is reasonable and protection is required. A cycle takes minutes, not hours. |
| ESP32-S3 + ESP-NOW | Yes for 10, unproven for 50 | Airtime on one shared channel (W2). |
| Contact pairing at ~1% | Unknown, highest risk | No mechanism for persistent contacts (W4). |
| Microphones + buzzer relay | Not as simulated | Must stop to listen. The sim with that constraint fails (W1). |
| BNO085 shared compass | Plausible after calibration | Static offsets look tolerable (my run). Dynamic distortion is unmeasured. |
| Phototransistor lamp-finding | Optimistic | Range, ambient light and occlusion (W3). |
| Camera oracle | Fine for ≤ 10 robots | Arena and tag resolution don't scale (W5). |
| Hand-wired protoboards ×50 | No | Needs a carrier PCB. |

Bottom line: a 3–10 robot camera-assisted demo of the touch rules (build steps 1–4) can start next week with this BOM. The decentralized 50-robot life cycle can't yet. Hearing while driving, airtime, pairing and light are each a real engineering project.

### Where this could make money or make noise

1. **Science-museum and outreach exhibit (best near-term bet).** A table of 15–20 robots that eat, starve, pulse, stream and crawl to a light is a great piece of public engagement, and the LED colours already tell the story. It needs: the camera-assisted build (honest and robust), a smaller robot (r ≈ 50 mm) so 20 fit on a 2 × 1.5 m table, autonomous charging, and bumpers that survive kids. Small additions: a charging-dock design, an "attract mode", and a 30 s cycle preset.
2. **Teaching kit for swarm and bio-inspired robotics courses.** The sandboxed `makeBrain()`, browser sims and C++ port path make a good curriculum: students write a brain in the sim and flash it to a real robot. It needs: a carrier PCB, a $60–80 robot (drop the BNO085 for a cheaper IMU and drop mecanum for differential drive plus a turntable bumper, if the rules allow), and the replay test shipped.
3. **Self-reconfiguring cluster for logistics or inspection (long shot).** The "map from touch only, no infrastructure" idea is relevant to robots packed in tight spaces (warehouse totes, pipe or duct crawlers) where RF and vision are poor. Nothing here shows a task yet (open question 8). Showing a collective push or transport through clutter would be what gets industry to call.

### Small additions with big payoff

1. **Stop-to-listen in the brain** (W1). It is probably a few lines and decides whether the headline survives hardware.
2. **Modulated IR beacon instead of a lamp.** A 38 kHz IR LED array plus 4–8 TSOP-style receivers per robot gives bearing that is robust to ambient light, for a few dollars, and it's a standard industry trick (from memory of common practice). It also doubles as the dispersal-site marker.
3. **One aggregate-airtime line in the sweep output** (swarm kbit/s at the chosen rate). Cheap, and it settles W2 one way or the other.
4. **A carrier PCB** with the DevKit socket, two DRV8833s, the mux, the expander, the buck, the battery sense and JSTs. About $5 per board at volume (from memory of typical fab pricing). It turns 50 robots from a soldering marathon into an afternoon of assembly.
5. **A one-sector bench video** (Velostat force curve plus a braked-mecanum push test) on the project site. It's the single most convincing thing for a hardware audience.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 5 | Many imperfections are modelled well (pairing, loss, drift, skin), but hearing while driving is free and removing it drops the cycle from 5/10 to 0/10; airtime and light range are also unrealistic. |
| B2 | Path to a physical build | 6 | The BOM, pin plan, power and build plan are credible for a 3–10 robot start, but there is no bench data, no pairing mechanism, the arena for N ≥ 20 is unstated and large, and 50 hand-wired robots aren't a plan. |

---

## 5. The Naturalist (Subject-matter expert (Dictyostelium biologist))

*Checks fidelity to the real slime mold and suggests biology worth borrowing.*

**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Major revision · **Confidence:** 4 / 5 (high on the organism, moderate on the robotics, which I checked only where it touches the biology)

### Summary
This version answers the biology criticisms of v1 in code, not only in words. Aggregation now starts with starvation. Hungry robots become "competent" and relay clicks with a delay and a refractory period, so waves move outward from the first spontaneous firer, and robots move toward the click they heard and fall into streams. Slug onset no longer depends on N. The slug moves toward a lamp, culminates when its map says it is in the light, and divides into a front "stalk" and dispersing "spores". The life cycle now runs in the organism's order. The relay is also the one borrowed mechanism with an ablation behind it, and that ablation matters: without relay, 36% of robots join a slug and 5% of runs succeed, compared with 64% and 55% with relay (`paper/generated/numbers.tex`, `tab_cycle.tex`).

My two concerns are these. First, apart from the relay, the borrowed biology is decorative. The starvation trigger, the stalk/spore split and spore "germination" are never tested against an alternative, and two of them do not do what the response letter says they do. Second, the main failure the paper reports, poor recruitment and fragmentation (open question 3), is the problem the organism solves with mechanisms the paper does not yet use: a tip that keeps signalling after aggregation, competition between centres by firing frequency, and density sensing before signalling begins. I reproduced the committed baseline exactly and ran one small probe, reported below.

### Strengths
- **The relay is a faithful excitable medium, and its design is clever.** In `sims/v4-relay-cycle.html:225–231`, a competent, non-refractory robot that hears a click fires once after 0.3 s and then ignores clicks for 4 s. Robots that relay a wave reset their own spontaneous timer, so the first pacemaker entrains everyone its waves reach. Bearing is updated only on a pulse accepted while non-refractory (`:226–231`), so a robot locks onto its *upstream* neighbour, and the downstream echo 0.3 s later falls inside its refractory window. This is the robot version of how adaptation lets amoebae ignore the back of the cAMP wave. I was pleased to see it.
- **The timescales are in proportion.** Delay to period is 0.3/6 = 0.05 and refractory to period is 4/6 ≈ 0.67. From memory, early aggregation has a cAMP period of roughly 6 min, a relay delay of tens of seconds and an absolute refractory period of a few minutes, which gives similar ratios. Waves are also much faster than the movers (one 15 r hop every 0.3 s against 1.6 r/s wheels), as in the organism, where waves cross a field many times faster than cells crawl.
- **Food reverses commitment.** A starving robot that smells food returns to feeding (`:221`). Early developing amoebae can also be returned to growth by food. This detail is correct and easy to miss.
- **Deviations are named.** The introduction (`slugbot.tex:58`) describes the organism accurately. Sec. 4 (`:145`) and Table 3 (`:191–213`) say plainly that the slug is the wrong shape and that interior robots brake while real cells crawl. Sec. 8 (`:333`) calls the stalk "a gesture". A biologist can trust this paper's account of its own fidelity, with the exceptions below.
- **The relay ablation is a control that could have failed.** Removing relay while keeping chemotaxis toward heard pulses (`jobs.mjs:123`, `:222` of the sim) lowers recruitment, so the borrowed mechanism measurably does work.

### Weaknesses
1. **[major] Only one borrowed mechanism is tested for function (N2).** Relay is ablated. Nothing else is. The starvation trigger is never compared with a v1-style food beacon or a timer. All outcome runs set `food0: 0, regrow: 1e9` (`experiments/jobs.mjs:119`), so the swarm starts starved and the feeding stage never runs in any reported number. The refractory period, which the paper names as the source of the waves (`slugbot.tex:170`), is never swept: there is no refractory = 0 arm to show that waves and streams disappear. The stalk/spore split has no measured job. Neither the stalk share nor the stalk's 20 s landmark appears in any results file or figure. As it stands, Table 3 lists borrowings but the evidence covers one of them.
2. **[major] The response letter overstates spore germination.** RESPONSE.md (Naturalist item 8) says "germination is gated by finding food in the sense that hunger resets only on food." The code does not do this. When a spore finishes, `setStage(m,m.cycle+1,0,P);m.h=0` (`sims/v4-relay-cycle.html:263`) resets hunger to zero whether or not food is present, and stalk robots do the same after 20 s (`:258`). A spore that lands on bare ground is "fed" for another 25 s. Table 3's "Spores germinate on food: partly" is generous. The honest entry is "no, timer".
3. **[major] The stalk is assigned at the wrong time, for the wrong reason, and it comes back to life.** In the organism, prestalk and prespore fates are set during aggregation and the mound. Cells differentiate, sort (prestalk to the tip), and the tip then leads the slug. In v4 the role is decided only on entering stage 4, *after* culmination, by each robot's projection on its own map (`:146–150`). So the "stalk" cannot lead, steer or signal during migration. Each robot decides alone, so the overall stalk fraction is not regulated. After 20 s, stalk robots re-enter the cycle with hunger reset (`:258`). The stalk cells' altruism, which is the point of the comparison, is missing. Sec. 5's "gesture" is fair, but Table 3's "partly" overstates it.
4. **[major] Signalling stops at slug onset, which the organism does not do. This is a likely contributor to the recruitment failure, though my probe did not confirm it.** On entering the slug stage, pacemaker and relay state are cleared (`:142`, `fireAt=-1 … pace=false`). From then on, stragglers still in stage 1 hear nothing from the body they should join. In *Dictyostelium*, the aggregation centre becomes the tip, which keeps emitting cAMP waves through the mound and slug stages. Late cells are still recruited, and in the slug the waves from the tip coordinate the cells' forward movement (scroll waves in the slug; Siegert & Weijer, early 1990s, from memory). The paper says "only about two thirds of the swarm ever join a slug" (`:296`) and puts this down to earshot and multiple pacemakers. It does not test the organism's own answer. See probe below and Borrow #1.
5. **[minor] There is no competition between centres by frequency.** Every pacemaker fires with the same 6 s period (`:231`), so when centres meet, the boundary is set by timing, not by which centre is faster. In the organism, the centre that pulses faster captures territory, because its waves reach cells first and leave them refractory. Over aggregation the period also shortens, from about 6 min to about 2 min (from memory). Table 3 says "first or fastest wins: partly". In the code it is "first wins, never fastest". Open question 3 asks "can a faster center reliably win?". In the model it cannot, because no centre is faster.
6. **[minor] "Group-size regulation: partly" (Table 3) is not size regulation.** Several slugs form because several pacemakers win separate patches. Nothing breaks up an aggregate because it is too large, as counting factor does for oversized streams. The rule "turn slug when the map stops growing" (`:185`) is a sensible criterion for the end of aggregation, but it is not a size regulator. The table should say "no".
7. **[minor] The slug steering is not the organism's mechanism, and Table 3 should say so.** Each robot steers using its own light sensor and a COM from gossiped maps (`:240–245`). In the slug, steering is done by the anterior tip, and the rest follow, coordinated by waves from the tip. The paper's novelty depends on gossiped body maps, which is legitimate engineering, but this is the largest departure from the organism and it is missing from Table 3. A row "Slug cells coordinate by waves from the tip | Each robot steers on its own COM map | no" would be honest.
8. **[minor] Wording.** Table 3's "Phototaxis away from food" (`:207`) is muddled. Slugs move toward light, and that they also leave the feeding area is a consequence, not part of the mechanism. "The spores wait for food" (`:58`) is right, but the sim does not do it (W2).

**Probe I ran (scratch copy, `/tmp/scratch-naturalist/`).** First, the baseline (`v4cycle`, own maps, 10 seeds) reproduced the committed values exactly: N=35 gives 7/10 successes with 0.64 joined, and N=50 gives 5/10 with 0.62 joined, the same as `tab_cycle.tex`. Then I let the robot that was the pacemaker keep clicking every 6 s during the slug stage, a crude "tip keeps signalling" change of two lines. Result: N=35 gave 4/10 successes, 0.63 joined, 0.39 culminated; N=50 gave 4/10, 0.70 joined, 0.36 culminated. That is no clear improvement in 10 seeds, and if anything culmination fell. So my W4 hypothesis is *not* supported by this crude version. The old pacemaker usually is not at the front of the slug, and a stage-1 robot can join a moving slug only by touching it. I report this so the authors don't take Borrow #1 on faith. It needs the tip to be at the front and the waves to carry the slug stage as well.

### Requests for the next version
1. Add single-variable biology ablations to `cycle_outcomes` with 10 seeds: refractory = 0 (do waves and streams disappear?), food-beacon trigger in place of starvation (with feeding actually running, `food0 > 0`), and stalk share = 0. (W1)
2. Correct RESPONSE.md and Table 3 on germination, or implement it: hunger resets only on `obs.food.here`. (W2)
3. Assign fates in the mound, let prestalk robots sort to the front and lead, and measure the realized stalk fraction. (W3)
4. Make pacemaker period depend on something local, such as own-map size, and report whether the number of slugs falls at N=80. (W5, open question 3)
5. Fix Table 3 rows for group size, pacemaker competition and slug coordination. (W6, W7)

### Questions for the authors
1. Do the stragglers at the end of a run have their timers reset by a pulse heard just before the pacemaker turned slug, or are they too far away to have heard anything? A per-robot log of last-pulse time would separate "out of earshot" from "abandoned at slug onset".
2. How many robots are in the stalk at N=50 and N=80, and how much does that vary between seeds?
3. Is the stalk's 20 s landmark used by anything (the next cycle, the spores)? If not, what is it for?

### What *Dictyostelium* actually does
| Real mechanism | What the work does | Accurate? | Missing |
| --- | --- | --- | --- |
| Starvation (hours) makes cells competent to signal | Hunger threshold, then "competent" (`:222`) | Yes | Not tested against an alternative trigger |
| Early developing cells revert to growth if fed | Food during stage 1 returns robot to feeding (`:221`) | Yes | — |
| Density sensing before signalling (secreted factors such as CMF) | None. Lone robots become pacemakers and later give up (`:233`) | No | Quorum-gated competence (Borrow #3) |
| cAMP relay: threshold, delay, refractory, outward waves | 0.3 s delay, 4 s refractory, waves (`:225–231`) | Yes, with good ratios | No refractory sweep |
| Adaptation, so cells ignore the back of the wave | Bearing taken only from the first accepted pulse | Yes, nicely | — |
| Centres compete by frequency; period shortens over time | Fixed 6 s period, first wins | Partly | Frequency competition (Borrow #2) |
| Head-to-tail streams | Move toward the upstream click | Yes | — |
| Counting factor breaks up oversized streams | Several pacemakers give several slugs | No | Real size regulation |
| Tip keeps signalling in mound and slug | Relay stops at slug onset (`:142`) | No, not named | Borrow #1 |
| Slug moves as a unit, led by the tip | Each robot steers on its own COM map | No, not named in Table 3 | — |
| Slug shape: narrow tip | Teardrop with wide head | No, named | — |
| Most slug cells crawl | Interior robots brake | No, named | Borrow #5 |
| Phototaxis to the dispersal site; culmination cued by environment | Lamp; culminate when a lit robot is near the map COM | Yes / partly | Thermotaxis, ammonia |
| Prestalk/prespore fates set in mound, ~20:80, regulated | Front 20% of own map at culmination | Partly (ratio only) | Timing, sorting, regulation |
| Stalk cells die | Stalk revives after 20 s | No | A lasting role |
| Spores germinate only on food | Hunger reset by timer (`:263`) | No (response says otherwise) | Food gating |

### Borrow these next
Ranked by how much I expect each to help the paper's own failure mode, recruitment and fragmentation.

1. **A persistent, signalling tip.** Let the leading robots, or prestalk robots sorted to the front (see 4), keep firing periodic clicks during the slug stage, and let stage-1 stragglers relay and stream toward them as before. Let the slug stage pass to them by touch when they arrive. The waves could also give rear robots a "which way is forward" cue, reducing how much the COM map is needed. My crude probe (pacemaker keeps clicking, wherever it is) did not help, so this needs the tip to really be at the front.
2. **Frequency competition among centres.** Make a pacemaker's period shorten as its own map grows, for example period = 6 s × (8 / own-map size)^0.5 with a minimum value. The faster centre's waves then reach the boundary first, its robots are refractory when the slower centre's waves arrive, and the slower centre loses territory. This predicts fewer slugs at N=80 and can be tested in one sweep.
3. **Density-gated competence.** Allow a robot to fire spontaneously only after it has heard or touched at least k other starving robots recently. This copies the organism's secreted density signal. It should stop the isolated-pacemaker problem the paper already found (`slugbot.tex:161`) and stop small, doomed centres from competing.
4. **Fate bias from internal state, set early.** In the organism, a cell's nutritional history and cell-cycle phase at starvation bias whether it becomes stalk or spore (from memory: glucose-rich, well-fed cells tend toward spore). For robots the obvious analogue is battery: low-charge robots become prestalk in the mound, sort to the front, lead and signal, and then stay as a stationary relay or landmark. That is a sacrifice that costs the swarm the least. Regulate the ratio by gossip, so that if the prestalk share in a robot's map falls below 20%, the frontmost prespore robots convert, as each half of a cut slug restores its proportions.
5. **Interior crawling.** Let braked robots push weakly toward the head. In the organism, cells throughout the slug contribute motive force (from memory, Inouye & Takeuchi). Open question 5 already proposes this test.
6. **Food-gated germination.** A one-line fix (W2): spores that find no food stay "spores" and keep hunger high, so they rejoin the next aggregation sooner.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Stages, starvation trigger and refractory relay now run in the organism's order for its reasons, but signalling stops at slug onset, fates are set post-culmination, and germination/size-regulation are overstated in Table 3 and RESPONSE. |
| N2 | Biology used for function | 5 | Only the relay is ablated (36% vs 64% joined, 5% vs 55% success); starvation trigger, refractory period and stalk/spore split are untested, and feeding never runs in reported runs. |

---

## 6. The Postdoc (Meta-reviewer)

*Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal.*

**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

### The short version

The five reviewers agree more than their recommendations (four Major, one Reject) suggest. All five say the engineering is now trustworthy. I confirmed that too: the contract test passes with its negative control, the determinism test passes, and `python3 experiments/plot.py` on a copy regenerates `paper/generated/` byte for byte. All five also say the sentences have run ahead of the data. The problems are no longer hidden reads in the code. They are in the inference: what the metrics can detect, what the comparisons hold fixed, and how strongly the abstract states things.

I checked every load-bearing claim I could in about six minutes of runs plus analysis of the committed JSON. Almost all of them hold. Three findings move headline sentences, and I reproduced each one:

1. **The slug-speed metric is blind to bad maps.** With messages at 0.25 Hz, preformed N = 50 slugs move *faster* (0.308 to 0.343 of wheel speed, 3 seeds) than with the default 5 Hz (0.201 to 0.216).
2. **The maps do cost something.** Paired over the shared seeds, own maps culminate 9.7 points less than the oracle (95% CI −15.3 to −4.1), and McNemar on success gives 7 vs 1 discordant pairs, p = 0.070. With pairing error at 5% in the life cycle, joined share stays near 0.7 but culminated share collapses (2/10 runs succeed). That failure is in the maps, not in recruitment.
3. **The headline life cycle relies on hearing while driving.** When robots that are moving cannot hear, which is what DESIGN.md:114 prescribes, N = 50 succeeds in 0/10 runs instead of 5/10.

None of this is fatal for a perspective. All of it is fatal for "maps steer as well as an oracle" and "not the maps" as written. The repo is in good enough shape that the fixes are mostly a week of honest rewriting plus three focused sweeps.

### Where the reviewers agree

- **The contract and reproducibility are real.** The Advisor, R2 and the Champion each ran `test_contract.mjs`. R2, the Naturalist and the Builder reproduced committed cycle rows exactly. I agree.
- **"Only shared medium is physical contact" is false.** The Advisor (W1) and R2 (W3) both make this point, and the Builder implies it. `slugbot.tex:51` and `:350` and `README.md` all say it, while the relay is a 15 r acoustic broadcast and the gossip is planned for ESP-NOW radio.
- **The oracle arm changes more than one thing.** The Advisor (W2), R2 (W4) and the Champion (W1) found the same confound: a different arrival test and the lost-robot exit switched off.
- **The paired data are unused, and the gap is not "within the noise".** The Advisor, R2 and the Champion each independently computed 7 vs 1 discordant pairs and p ≈ 0.07.
- **The "hop-count law" is really 1/T × √h.** The Advisor, R2 and the Champion each fitted h^0.54 T^−1.09, and the loss term p is never varied.
- **The per-N success trend is read from noise.** The Advisor, R2 and the Champion all flag it.
- **The obvious neighbours are missing from related work.** The Advisor, R2 and the Champion name BEECLUST, pulse-coupled oscillators and cooperative localisation.
- **Lead with v4.** The Advisor, R2 and the Champion all object that Fig. 2 is v1 evidence in the lead position.
- **Pairing error must be tested in the life cycle, not only in preformed slugs.** The Advisor (W7), R2 (W3) and the Builder (W4) all ask for this.
- **The lamp is too easy.** R2 (W2) and the Builder (W3) both point out that it gives a global bearing at any range, plus an intensity that encodes distance.

### Where they disagree, and who's right

1. **Reject (R2) or Major (everyone else)?** As a Frontiers perspective, Major is right: the idea is interesting and most claims can be fixed by saying less. For ANTS/DARS, R2's verdict is fair *today*. The central quantitative claim (Table 2) rests on a metric I confirmed cannot fail in the direction that matters. R2 is not being hostile here. R2 is correct.
2. **Does Table 2 show "maps as good as an oracle"?** The Champion lists it as the paper's strongest result (Strength 1, "case for acceptance"). R2 (W1) says the metric is blind. **R2 is right.** I reran the 0.25 Hz probe and got R2's numbers to the third decimal. The speed is the true COM of all N robots (`jobs.mjs:51-61`), so a fragmenting swarm that chases the lamp scores well. The Champion's broader praise of the contact-gossip map as a primitive is still valid. It just isn't *shown* by Table 2.
3. **Do failures come from "recruitment, not maps"?** The Champion (Strength 4) accepts this because joined share is 64% in both arms. The Advisor (W2) says the maps cost about 10 points of culmination. **The Advisor is right.** I confirmed joined 0.644 vs 0.641 but a paired culminated gap of −9.7 points, CI excluding 0. My pairerr = 5% run adds to this: joined 0.70 on average, culminated about 0.25. Recruitment is the larger loss, but the maps are not innocent.
4. **Is arrival "near-tautological" on own maps?** R2 (W2) says it is, citing `\failNoArrOnlyOwn` = 0. The Advisor (W3) says it is a knife edge. **The Advisor has the better reading.**
   - `\failNoArrOnlyOwn` counts runs that fail *only* on arrival (`plot.py:321`). Three own-map runs culminated without arriving, but they also failed the half-swarm test, so the macro hides them.
   - Fifteen of the 37 own-map front distances lie in [4.6, 5.06] r. Moving the disc radius to 4.5 r drops own-map successes from 22 to 17, while the oracle's stay at 28.
   - So arrival *can* fail. It is marginal by design, not guaranteed.
   - R2's underlying point stands: the bearing is global, and intensity encodes range. Only the word "tautological" is too strong.
5. **Does slug fragmentation lower the speed or raise it?** The Champion reads L/W 3.84 at N = 10 as shape, R2 as fragmentation. R2's reading fits the 0.25 Hz probe, where the share of robots still in a slug fell to 0.82–0.94 while speed rose. I'd call this "probably fragmentation, not measured as such".
6. **Is the borrowed biology functional?** The Champion and Naturalist credit the relay ablation. The Naturalist (N2 = 5) says it is the *only* tested borrowing. Both are right. These are not in conflict: one ablation that bites is a strength, and the missing others are a gap.
7. **Static compass offsets.** The Builder (σ = 15°) and R2 (10–20° bias) both found them tolerable. They agree, and that is a nice robustness result the paper could report.

### Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes with negative control | A, R2, C | Confirmed | Ran `node experiments/test_contract.mjs`: "all contract checks passed". `test_determinism.mjs` also passes 3/3. |
| `plot.py` regenerates `paper/generated/` byte for byte | C | Confirmed | Ran on a copy; `diff -rq` is empty. |
| Abstract/conclusion say "only shared medium is physical contact" | A, R2 | Confirmed | `slugbot.tex:51`, `:350`; README.md:7. |
| Oracle changes the arrival rule and disables the lost exit | A, R2, C | Confirmed | `v4-relay-cycle.html:251` (`obs.oracle.site<P.siteR` vs `esite` within `P.arrive`), `:243` (`&&!obs.oracle`). |
| Paired success 7 oracle-only vs 1 own-only, McNemar p ≈ 0.07 | A, R2, C | Confirmed | Python on `cycle_outcomes.json`: 21 both, 7 vs 1, exact p = 0.0703. |
| Paired culminated gap −9.7 pts (CI −15.1 to −4.3) | A | Confirmed | I get −9.72 (t-CI −15.3 to −4.1); the small CI difference is t vs z. |
| Joined share ≈ 64% in both arms | C, A | Confirmed | 0.644 vs 0.641. |
| Own-map success 17/22/22 at 4.5/5.0/5.5 r; 0.5 Hz 3→18; cut 0.4 gives 25 vs 34 | A | Confirmed | Re-scored committed rows: exactly these numbers. |
| 14 of 37 own-map fronts in 4.6–5.06 r | A | Confirmed (15 with closed bounds) | Same script. |
| Knee ∝ h^0.54 T^−1.09; 1/T-only R² 0.83 vs 0.89; ratios fall with N | A, R2, C | Confirmed | Fitted `tab_scaling.tex`: exponents 0.543 and −1.088; R² 0.83/0.886; ratios 1.28 → 0.68. |
| Loss p never varied in the scaling sweep; 5 seeds | A, R2 | Confirmed | `run_sweeps.mjs` scaling uses `SEEDS.slice(0, 5)` and no loss axis. |
| Per-N trend 70% → 40% from n = 10 cells; 0.5 Hz row 70/20/70/20 | A, R2, C | Confirmed | Successes by N: default 6/7/5/4, slowcomms 7/2/7/2. |
| Slug speed is the true COM of all N robots | R2 | Confirmed | `jobs.mjs:51-61` (`truthCom(sim.U)`). |
| 0.25 Hz messages give a *faster* slug (0.308–0.343) | R2 | Confirmed | Patched a scratch `v4slug` to take `mhz`. Seeds 11/22/33 give 0.323/0.308/0.343 vs default 0.216/0.201/0.211; still-in-slug 0.82–0.94. |
| Other rows of R2's probe table (20% pairerr, drift, 0.25 s TTL; largest body) | R2 | Unverified | Not rerun; consistent with the 0.25 Hz row. |
| Lamp bearing is global; intensity encodes distance | R2, B, A | Confirmed | `v4-relay-cycle.html:361`. |
| Arrival is "near-tautological" for own maps (`\failNoArrOnlyOwn` = 0) | R2 | Refuted as stated | The macro counts arrival-only failures (`plot.py:321`). Three own runs grew without arriving; the threshold re-score shows arrival is marginal. |
| Gossip delivered to geometric neighbours `u.nb`, not gated by `tthr`; pairerr never misroutes | R2 | Confirmed | `:385` delivers to `u.nb`; pairerr only rewrites IDs (`:358`). Note that `u.nb` is physical overlap, so delivery is still contact-limited. |
| Wrong IDs drawn from all of `U` | A, R2 | Confirmed | `:358` `Math.floor(Math.random()*U.length)`. |
| N = 120 cycle succeeds in 1/5 for both arms | R2 | Unverified | Not rerun (compute budget). |
| Outcome runs start starved (`food0: 0`) | R2, N, B | Confirmed | `jobs.mjs` `v4cycle`: `{ food0: 0, n, regrow: 1e9 }`. |
| Food-present cycle gives 4/10 at N = 50 | R2 | Unverified | Not rerun. |
| Hearing ignores robot speed; deaf-while-moving drops N = 50 from 5/10 to 0/10 | B | Confirmed | Added `P.deaf` (no pulse if `u.v>0.05`) in a scratch copy: 0/10 succeed, joined 0.20–0.42, slug onset 69–659 s. The RNG stream shifts, so this is not strictly paired. |
| DESIGN.md:114 says to listen while stopped or slow | B | Confirmed | Read the line. |
| `pairerr` cycle condition coded but never swept | A, B | Confirmed | `jobs.mjs` sets `pairerr = 5`; `run_sweeps.mjs` lists only default/oracle/slowcomms/norelay. |
| Life-cycle pairerr lowers success (B: 5→4→2 at 0/1/5%) | B | Confirmed at 5% | Ran the committed `pairerr` condition, N = 50, 10 seeds: 2/10. Joined 0.72 on average, culminated 0.25. 1% not rerun. |
| Arena 90 r² per robot, aspect 1.6 (N = 50 ≈ 8.5 × 5.3 m at r = 100 mm) | B | Confirmed | `:345`, `:280`; arithmetic. |
| BOM $121.31 core, $42.76 decentralized | B | Confirmed | Summed `bom.csv` by variant. |
| ESP-NOW airtime (~540 kB/s swarm payload) exceeds the channel | B, R2 | Unverified | The arithmetic is right; the PHY rate is from memory, and the per-neighbour vs broadcast accounting needs the authors. |
| Spore and stalk hunger reset on a timer, not on food | N | Confirmed | `:258`, `:264` `setStage(...);m.h=0`. This contradicts RESPONSE.md:101. |
| Relay and pacemaker state cleared at slug onset | N | Confirmed | `:142` (`m.pace=false;m.fireAt=-1`). |
| All pacemakers fire with the same period | N | Confirmed | `:231`; only the initial `pt` is randomised. |
| Fig. 2 comes from the v1 simulator | A, R2, C | Confirmed | `slugbot.tex:145`, `:150` say so. |
| BEECLUST, Mirollo–Strogatz, Roumeliotis, Garnier not cited | A, R2 | Confirmed | Grep of `refs.bib` (27 entries) finds none. Kilobot is cited. |
| "This is version 2…" in the abstract; changelog structure | C | Confirmed | `slugbot.tex:51`, `:400`, Table 3 v1/v2 columns. |

### What to ignore (for now)

- **Commercial routes, museum exhibit, teaching kit, carrier PCB, assembly hours** (Builder). These are good for later but out of scope for a perspective's acceptance.
- **A full 802.11 PHY/collision model** (Builder W2, R2 W3). For now, a swarm-level airtime *budget*, plus setting the default rate near the knee, answers the question. A simulator of contention is a separate paper.
- **30 seeds per N and N ≥ 120 life cycles** (R2 request 5). Drop the N-trend claim instead. Treat scaling past 100 as an open question with one honest probe, not a sweep.
- **Most of the Naturalist's "Borrow these next" list** (frequency competition, density-gated competence, battery-biased fates, interior crawling). They are excellent open questions. The Naturalist's own probe showed the cheap version of the signalling tip does not help, so none of them belongs in this revision. Two exceptions are in the plan: fix the germination claim, and fix Table 3.
- **The IR beacon swap.** Model the lamp honestly first.
- **Slug shape at N = 10** and the 5.5 s minimum migration. These are minor once the metric is fixed.

### The revision plan

#### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | Rewrite the abstract, conclusion and README headline. Use "maps built only from contact" or "touch-first" (never "only shared medium"), "checks the decision function reads only its observation" (not "prove"), drop "tested hop-count law", drop "not the maps" and "version 2 … self-review" | S | A W1, W6; R2 W3, W6; C W4 | `grep -n "only shared medium\|prove\|not the maps\|version 2" paper/slugbot.tex README.md` returns nothing that the data contradict |
| M2 | Map-sensitive slug metrics and a no-map control. Add largest-body share, its own speed and time to break-up to `v4slug`. Add a local-only steering arm (free-arc direction, contact-count size). Report 0.25 Hz and 5% pairerr rows | M | R2 W1; C W3 | A new Table 2 where degraded maps visibly lose on the body metric, and own maps sit measurably above the no-map arm, or the paper says they don't |
| M3 | A one-variable oracle (COM and size only; same arrival and lost rule) and paired analysis. Report McNemar and the paired culminated CI. Add a threshold-sensitivity panel (disc 4.5/5/5.5 r × culminated 0.4/0.5) or make culminated share and front distance the primary endpoint | M | A W2, W3; R2 W4, W5; C W1 | Sec. 7 states the map cost as "X ± Y points" from a paired, single-variable comparison robust to the threshold |
| M4 | Refit the scaling law with free exponents. Add bootstrap CIs on knees, 10 seeds and a loss axis (p ∈ {0, 10, 30, 60}%). Rewrite Sec. 6.4 around f* ∝ h^α/T | M | A W4; R2 W6; C W2 | Fig. 5 has per-knee error bars; α with CI is in the text; the (1−p) factor is tested or removed |
| M5 | Commit the life-cycle runs that hardware will break. Add `pairerr` at 1% and 5%, and a deaf-while-moving sensor model with a stop-to-listen brain rule, to `cycle_outcomes` | M–L | B W1, W4; A W7 | Sec. 7 reports both conditions. The hardware pairing budget is set from life-cycle success. The headline cycle runs with the stop-to-listen rule, or the paper states plainly that it needs hearing on the move |
| M6 | Related work: BEECLUST, pulse-coupled oscillators/firefly sync, cooperative localisation and distributed centroid estimation, Dicty-inspired robot aggregation. Restate the delta against each | S–M | A W10; R2 W8 | Each is cited from a checked source, and "What is new" names the delta per neighbour |
| M7 | Delete "Success falls with swarm size…" or fit a logistic model in N with a CI | S | A W5; R2 W5; C W5 | No per-N claim without a CI |

#### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | Lamp realism: finite range, SNR-dependent bearing noise, occlusion by robots. Or a control where only edge robots see the lamp and the heading travels by gossip | M | R2 W2; B W3 | One row in Table 2 and one in Sec. 7 under the harder lamp |
| S2 | Restructure: neutral title, open with the contact-gossip map, move v1 history and Fig. 2 to an appendix (or regenerate Fig. 2 in v4) | M | C W4; A W8 | No "v1/v2" in the title, abstract or Sec. 1; the first results figure is v4 |
| S3 | Biology ablations: refractory = 0; starvation trigger vs a food-beacon trigger with `food0 > 0`. Fix germination (gate on food, or call it a timer). Fix the Table 3 rows (size regulation "no", pacemaker competition "first wins", slug coordination "no") and RESPONSE.md:101 | S–M | N W1, W2, W5–W7 | Table 3 matches the code. At least two more borrowed mechanisms have an ablation row |
| S4 | Swarm-level comms budget: aggregate bytes/s at N = 50 in one radio cell; set the default rate near 1.5× the knee and rerun the default cycle | S | B W2; R2 W3; C W7 | One line in Sec. 6.3 and DESIGN.md:148 replaced with a computed number |
| S5 | Draw wrong IDs from nearby robots; optionally let pairing error misroute a delivery | S | R2 W3; A W7 | Sec. 6.3's "same body" sentence is tested or deleted |
| S6 | State the floor area per N at r = 100 mm in DESIGN.md and the build plan | S | B W5 | The build plan names a room size and tag resolution |

#### Nice

- Commit to a predicted knee at N = 200 (from α) before running it (A Q3, C Q3). Effort S–M. Done when the prediction is in the repo history before the result.
- Log the dropped knee combinations in `plot.py` `knee()` (A, red pen). Effort S.
- Add one N = 120 probe (5 seeds per arm) reported as an open question. Effort S.
- Report the static-compass-offset tolerance that the Builder and R2 both found (S).
- Add a one-sector Velostat bench sheet once any hardware exists (B W6). Effort M.

### Reframing the story

**One-sentence claim.** *"Robots that exchange relative-position notes only through physical contact can each keep a map of the body they belong to; we measure what that map costs (a gossip rate that grows as roughly √h/T and a pairing-error budget near 1%) and what it buys a migrating collective against a no-map baseline and a ground-truth oracle, inside a Dictyostelium-ordered life cycle whose excitable relay demonstrably recruits the swarm."*

**Framing that survives Reviewer 2.**
- Present the contact-gossip body map and the enforced sensing contract as the contribution. Present the slime-mold life cycle as the testbed and demonstration, not the claim.
- State the non-contact channels (sound for recruitment, light for the goal, radio for carrying messages) up front as part of the design. Claim only that the *maps* are contact-built.
- Report the map's effect as a paired, single-variable number with a CI on a metric that fails when the maps fail, even if that number is "the map costs 10 points of culmination and buys Z over no map".
- Report the √h scaling as the finding it is. The paper's own parallel-paths story already predicts it.
- Say "the relay is the one borrowed mechanism we have shown does work", and list the rest as hypotheses.

**Distance to each venue.**
- *Frontiers perspective (roll-up ≥ 6.5, floors ≥ 5, no Reject):* today the roll-up is 5.5, with R2 = 4 and P1 = 4 below the floor and one Reject. M1, M3's analysis half, M4's refit, M6 and M7 are mostly writing and committed-data analysis. They should lift A1, R2, C1 and C2 by one or two points each and take P1 out of the critical band. Add M2 and this is within reach in one iteration.
- *ANTS/DARS full paper (≥ 7.5, floors ≥ 6, A1/A2/R1/R2 ≥ 7):* far. It needs all seven Musts, including the new experiments (M2, M3, M5), and at least S1. Even then R1 depends on how the map fares once the lamp is made harder. Realistically that is two iterations.

### Note to the author

You did the hard part. Last round the code was the problem. Now the code is the strongest thing in the repo, and I could check every claim the reviewers made in minutes because of it. What is left is mostly about letting the data speak in their own size. Your body text already hedges well. The abstract and conclusion are the parts promising more than Table 2 and Fig. 6 can deliver.

Two things I'd take personally, in a good way:

1. The 0.25 Hz probe. A slug that goes faster with worse maps is telling you the speed metric measures the lamp, not the map. Build the metric that can fail, and the no-map control, and you will finally know whether the map matters. Whichever way it comes out, that answer is the paper.
2. The deaf-while-moving result. Your own hardware doc says the robots can't hear while driving, and the cycle dies without that ability. That's an afternoon of stop-to-listen logic, and it's exactly the kind of fix that makes a builder trust you.

Don't chase every borrowing the Naturalist listed this round. Keep them in the open questions, where they'll attract people. Fix the germination wording today; it's one line and it's the only place where the response letter says something the code doesn't do.

### Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 5 | 5 | Kept: every supporting claim (only-shared-medium wording, paired −9.7 pt culmination gap, h^0.54 fit) confirmed against the repo. |
| A2 | Statistical and experimental rigor | 5 | 5 | Kept: McNemar 7 vs 1, threshold re-score 17/22/22, 5-seed knees without CIs, unswept p all confirmed. |
| R1 | Robustness to hostile probing | 5 | 5 | Kept: the "tautological arrival" sub-claim is overstated (arrival is marginal, not impossible), but the score rests on confirmed points (blind speed metric reproduced at 0.25 Hz, global lamp, two-variable oracle). |
| R2 | Novelty and positioning | 4 | 4 | Kept: BEECLUST, pulse-coupled oscillators and cooperative localisation are confirmed absent from refs.bib; the delta is "the combination". |
| C1 | Significance of the contribution | 6 | 6 | Kept: the contact-gossip map is a citable primitive, but its benefit is not yet shown by a metric that can fail. |
| C2 | Clarity and narrative | 6 | 6 | Kept: changelog structure and the v1 Fig. 2 in the lead position confirmed. |
| B1 | Hardware realism of the model | 5 | 5 | Kept: deaf-while-moving 5/10 → 0/10 reproduced; global lamp and unmodelled airtime confirmed. |
| B2 | Path to a physical build | 6 | 6 | Kept: BOM totals and arena arithmetic confirmed; no bench data, no pairing mechanism. |
| N1 | Mechanistic fidelity | 7 | 7 | Kept: relay cleared at slug onset, timer germination and fixed pacemaker period all confirmed; deviations are mostly named. |
| N2 | Biology used for function | 5 | 5 | Kept: only the relay is ablated; outcome runs start starved (`food0: 0`) confirmed. |
| P1 | Verified soundness | 4 | 4 | No code bug, but three confirmed contradictions move headline sentences: the speed metric rises with worse maps, the paired map cost of −9.7 pts contradicts "not the maps", and the cycle fails 0/10 without hearing on the move. |
| P2 | Reproducibility and hand-off | 8 | 8 | Contract and determinism tests pass, plot.py regenerates every number byte for byte, AGENTS.md is complete; minor: the knee() drop is silent, and the pairerr condition is coded but never committed. |
