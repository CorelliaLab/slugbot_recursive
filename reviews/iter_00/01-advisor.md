# The Advisor — Review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

## Summary

v2 rebuilds the v1 perspective after a six-agent self-review. All robot logic now sits in a closed `makeBrain()` that a test runs in an empty VM context. Aggregation is triggered by starvation and spread by an excitable acoustic relay. Slug onset no longer uses N. Robots build their maps by gossip over contacts only. The paper makes four quantitative claims: own-map slugs move as fast as oracle slugs (Table 2), map quality degrades with pairing error (Fig. 4), the message rate the maps need follows a hop-count law (Eq. 5, Fig. 5), and life cycles succeed 55% of the time against 70% for the oracle (Sec. 7).

I checked the response against the code and reran parts of it. The contract test passes: `node experiments/test_contract.mjs` reports all 10 checks PASS. One life-cycle job (`v4cycle` with N=20, seed 11) reproduces its committed row byte for byte. The engineering standard is now high. The problem has moved from the code to the inference. Several headline sentences are stronger than the committed data, and in two places the data you already have contradict them once they are analysed properly.

## Strengths

Keep all of these.

- **The contract is real code, not wording.** It has a negative control (`test_contract.mjs:76-86`), checks bit-identical replay over two seeds, and sits on an `observe()`/`makeBrain()`/`step()` split. This is the right answer to the v1 critique.
- **Every number is a macro.** `paper/generated/numbers.tex` comes from `plot.py`, which comes from JSON. I found no hand-typed result.
- **Most of the hedging is honest and well placed.** Sec. 6.4 says "the constant is fitted, not derived" and names where the law misses. Sec. 7 says the oracle's lead is "within the noise". Sec. 4 flags the slug shape as reversed. The limitations section admits there is no task.
- **The outcome metric can now fail, and it does.** The no-relay control collapses to 5%. That is a control with teeth.
- **The pairing-error sweep turns a vague hardware worry into a number.** The "even 1% matters" claim holds up: COM error is 0.99 ± 0.07 r at 0% and 1.37 ± 0.04 r at 1% (my CI from `maps_vs_comms.json`, n=10).
- **Table 2 reports where own maps lose** (elongation at N ≤ 20) rather than hiding it.

## Weaknesses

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

## Requests for the next version

1. Make the oracle arm a one-variable swap. Re-run `cycle` and report paired differences (success via McNemar, culminated share via paired CI).
2. Add a threshold-sensitivity figure for success (disc radius × culminated fraction) and make a continuous outcome primary.
3. Rewrite the abstract and conclusion: remove "only shared medium", "prove" and "tested hop-count law", and remove "not the maps" unless item 1 supports it.
4. Extend the scaling sweep: vary p, use 10 seeds, add bootstrap CIs on knees, and fit the h exponent directly.
5. Run a life-cycle pairing-error sweep and set the hardware number from outcomes.
6. Remove the per-N trend sentence or model it properly.

## Questions for the authors

1. Why does the oracle arm also get a different culmination test and lose the abandonment rule? Which of the three differences explains the 7-vs-1 discordant pairs?
2. Was the 5 r success radius chosen before you saw own-map front distances clustering at 4.8–5.0 r?
3. With knee ∝ h^0.54, what would you now predict for N=200? Will you commit to that prediction before running it?
4. Does any brain path, now or planned, use `light.I` beyond a threshold?

## Red pen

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

## What would make me proud

- One headline claim, stated at exactly the strength of a paired, single-variable, threshold-robust comparison. For example: "contact-only maps cost X ± Y points of culmination relative to ground truth; recruitment costs Z."
- An empirical exponent for h with a mechanism (parallel paths) that you predicted before running N=200, and that the run confirms or refutes.
- A pairing-error budget derived from life-cycle outcomes, so that the hardware's first measurement has a pass/fail line.
- The candour you already show in Sec. 4 and Sec. 9 carried into the abstract.

You are close. The code now deserves a paper whose sentences are as disciplined as its test suite.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 5 | Body text hedges well, but the abstract and conclusion claim "only shared medium is contact", a "tested" h-law (data give h^0.54) and "not the maps" (paired culminated gap −9.7 pts, CI excludes 0). |
| A2 | Statistical and experimental rigor | 5 | 10 seeds and CIs throughout, but the paired seeds are unexploited, the oracle arm changes three things, success flips with a 0.5 r threshold shift, a per-N trend is read from n=10 cells, and the scaling knees have 5 seeds, no CIs and no p sweep. |
