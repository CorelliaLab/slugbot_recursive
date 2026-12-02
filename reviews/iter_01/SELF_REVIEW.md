# Self-review: Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle

*December 2, 2026 · Claude Opus 5.5 reviewers, no memory of the project*

## How this review was made

Each review was written by a separate instance of Claude Opus 5.5 started fresh, with no memory of building this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in parallel on a read-only snapshot of the whole repository at commit d93b513 (paper, simulations, experiments, hardware, site), following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute.

Per-review files are in this folder; the page version is at https://corellialab.github.io/slugbot_recursive/review.html. The process is described in [`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md).

## Summary

| # | Reviewer | Role | Recommendation | Confidence |
| --- | --- | --- | --- | --- |
| 1 | The Advisor | Lab PI | Major revision | 4 / 5 |
| 2 | Reviewer 2 | Hostile expert | Reject | 4 / 5 |
| 3 | The Champion | Ally reviewer | Minor revision | 4 / 5 |
| 4 | The Builder | Industry engineer | Major revision | 4 / 5 |
| 5 | The Naturalist | Subject-matter expert (Dictyostelium biologist) | Major revision | 4 / 5 |
| 6 | The Postdoc | Meta-reviewer | Major revision | 4 / 5 |

---

## 1. The Advisor (Lab PI)

*Settles for nothing but the best; red-marks everything to build an exceptional researcher.*

**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

### Summary

v3 rebuilds the life-cycle evaluation to answer last round's review. There is now a touch-only arm, a single-variable "exact positions" oracle, two membership oracles, paired statistics (McNemar on success, paired CI and sign test on culminated share), a 3×3 threshold sweep, and a hardware-robustness table at 20 seeds. The scaling law was refitted with free exponents and checked on held-out loss levels. The headline is that maps succeed in 29/40 runs, touch-only steering in 1/40 and the exact-position oracle in 21/40, so what matters is membership with memory, not geometry.

What I checked:
- `node experiments/test_contract.mjs` passes all checks (73 s).
- Three committed `cycle_outcomes` rows reproduce exactly: default and oraclepos at N=20, seed 11, and nomap at N=50, seed 22.
- The 20 overlapping default rows in `cycle_robust.json` and `cycle_outcomes.json` agree.
- I recomputed the McNemar p-values (12 vs 4 → 0.077; 28 vs 0 → 7.5e-9). Both are correct.
- I re-analysed the committed rows and ran one small exploratory probe (below).

The central comparison of maps against touch only is now as solid as anything I see at DARS. The secondary claims need more work. Those are the mechanism ("memory"), the oracle result, the √h exponent and the robustness "tolerates" statements. In several places the abstract states them more firmly than the experiments do.

### Strengths

Keep all of these.

- **A control that fails, and a large paired effect.** Touch only gives 1/40 against 29/40, with 28 discordant pairs to 0. The culminated share falls 33.8 points (CI −40.2 to −27.4). This is the paper's best result, and it is rigorous.
- **The oracle is now a one-thing swap of COM geometry** (`v4-relay-cycle.html:254,400`). It uses the same culmination trigger (`:260`), and the `!obs.oracle` exemption is gone. Reporting that the oracle is *worse*, with "we do not have a confirmed explanation", is exactly the candour I asked for.
- **The slug metric can now fail, and it does.** Degraded maps leave 45% of the swarm in the largest body. The warning that speed alone would have scored broken maps as better (Sec. 6.2) is a good methods lesson. Keep it.
- **The per-N trend sentence is gone**, and the reason is given (Sec. 7, last paragraph of the outcomes section).
- **The pairing-error budget is now set from life-cycle outcomes** (Table 7), not from map error. That is what I asked for.
- **The hearing ablation is a good experiment.** Hear-all / deaf+pause / deaf-no-pause gives 17 / 12 / 1 at N=20. It is a three-level dose with a clean story, and it turns a hardware worry into a requirement.
- **Every number is still a macro.** I found no hand-typed result in `slugbot.tex`.

### Weaknesses

1. **[major] The mechanism in the abstract ("because the maps' memory carries the body…") is inferred, not ablated.** The evidence is that the touching-component oracle collapses (kept 39% against 87%). That oracle changes more than memory:
   - its membership includes every touching robot of any stage (`v4-relay-cycle.html:401`);
   - an isolated robot gets C = [0,0], so it cannot steer back.

   I ran an exploratory probe that cuts memory directly: own maps with `ttl`=1.5 s instead of 4 s, N=35, seeds 11–88, using `v4cycle` with `over:{ttl:1.5}` (script in `/tmp/scratch1-advisor/probe.mjs`).
   - Result: 6/8 succeed against 8/8 for the committed defaults, and mean culminated share is 0.55 against 0.65.
   - Retention stays high (mean ≈ 0.92; six of eight runs at 1.0).
   - With `ttl`=1.5, the give-up timer (`lost>3`, brain line 250) fires at about the same time as under the memoryless oracle. Even so, the collapse in retention does not appear.

   This is n=8 at one N, so it is weak evidence. It does show that memory costs something but does not explain the oracle's collapse. *Standard:* a single-variable memory ablation, either a `ttl` sweep (1, 2, 4, 8 s) with paired outcomes or a touching-component oracle with a T-second hold. Until then, write "one candidate explanation is…", in the abstract as well.

2. **[major] The "exact positions" oracle is not purely geometry.** The map is recomputed at `maphz` = 4 Hz (`:208,288`), so `m.erel` is up to 0.25 s stale while the robot moves. The oracle COM is recomputed every step in `observe()` (`:384,400`). The oracle therefore differs in freshness as well as accuracy. That matters, because your own candidate explanation is "smoothing". *Standard:* add an oracle arm sampled and held at 4 Hz. If it closes the 29-vs-21 gap, you have your explanation. If it does not, you have a sharper puzzle.

3. **[major] For own maps, success is in effect a knife edge on the 0.5 share; the 5 r front criterion is close to definitional.**
   - Culmination needs at-site flags, and at-site means I ≥ 0.5, which is d ≤ `siteR` = 5 r (`:382`). The success radius is also 5 r (`jobs.mjs:168`).
   - In the committed rows, every own-map front distance below 5 lies between 0.6 and 4.98 r. Of the 30 own-map runs with share ≥ 0.5, 29 succeed.
   - Success therefore reduces to "culminated share ≥ 0.5". Five own-map runs sit at 0.48–0.52, and seven oracle runs at 0.47–0.52.
   - The 72%-vs-52% headline is driven by threshold crossings. The continuous difference is −5.0 points (CI −9.1 to −0.9).
   - Sec. 7 reads Table 6 as "own maps lead at 50% and 70%". At 70% that is 10 runs against 8.
   - *Standard:* say plainly that the front criterion is implied by the trigger. Make culminated share the primary endpoint in the abstract and conclusion, and keep binary success as secondary.

4. **[major] The h exponent depends on how h is measured, and the abstract names the wrong quantity.**
   - `v4scaling` averages hop eccentricity over every rate, including rates below the knee where the slug breaks up (`jobs.mjs:118-124`). At N=50, T=2, mean h is 4.1 at 0.25 Hz against 8.0 at 4 Hz. The T=2 cells therefore get a lower h, which contaminates the h regressor with T.
   - Refitting the same 12 knees with h taken at 4 Hz gives an h exponent of **0.61**, not 0.54. My seed bootstrap of the published fit gives 0.51–0.57, which covers seed noise only.
   - The abstract says "hop diameter". The paper measures mean eccentricity.
   - The intro says "tested on held-out body shapes", but Sec. 6.4 admits the elongated blobs relaxed to round (h 8.2–8.6 against 8.3). Those points test the loss factor, not shape.
   - *Standard:* measure h on the intact body, report exponent CIs from bootstrap over seeds *and* over the h definition, and say "sublinear (exponent 0.5–0.6), confounded with N" in the abstract. Drop "held-out body shapes" from the intro.

5. **[major] "Tolerates" is a failure to detect an effect, not an equivalence.** Pairing error of 5% at N=20 gives 9/20 against 12/20 for the default. Its paired Δ is +1 ± 8 points. *Standard:* state the equivalence margin you can exclude ("no loss larger than ~9 points of culminated share"), or run a TOST against a margin you name in advance.

6. **[major] The project site contradicts the paper.** `site/index.html:133` still says "Own maps succeed in 55%… oracle in 70%, within the noise". Line 132 still says the rate grows "as a simple hop-count law predicts". Line 128 repeats v2's "crawl as fast as with an oracle's true center". RESPONSE.md M1 says these were removed from the site, so on this point the response does not hold. *Standard:* generate the site's numbers from `numbers.tex`, as you do for the paper.

7. **[minor] Multiplicity.** There are six McNemar tests and six paired CIs against own maps, plus 16 robust contrasts, all unadjusted. Holm does not change the main conclusions, but say so.

8. **[minor] The scaling R² comparison mixes 3-parameter and 1-parameter models.** The values are 1.00 against 0.99 in logs, and 1/T alone already gives 0.90. Report AIC or held-out error instead.

9. **[minor] Table 2 has unstable cells.** Degraded maps at N=20 have L/W 1.55 ± 2.43, and the N=10 oracle has L/W 1.62 against 1.33 for own maps, with no comment. Flag the outlier and use a median, or drop the shape metric for fragmenting arms.

10. **[minor] The pooled CI ignores stratification by N.** Use a stratified test (Cochran–Mantel–Haenszel) or a mixed model with N as a factor, as a check.

### Requests for the next version

1. A memory ablation (`ttl` sweep or held-membership oracle), paired, at 10 seeds × 4 N.
2. An oracle arm held at 4 Hz, to separate freshness from accuracy.
3. Culminated share as the primary endpoint in the abstract and conclusion, plus a sentence on why the 5 r front criterion is near-automatic.
4. Re-measure h on intact bodies and report bootstrap CIs on both exponents. Fix "hop diameter".
5. Equivalence margins for every "tolerates" claim.
6. Regenerate the site from `numbers.tex`.

### Questions for the authors

1. Were the slug-rule parameters (`front`, `settle`, `push`, `lag`) tuned on own maps? If so, the oracle's deficit may be a tuning artifact. Have you retuned under the oracle?
2. Which of the touching-component oracle's differences (stage-agnostic membership, C = 0 when alone, no memory) explains the drop to 39% kept?
3. Using an h measured on the intact body, what knee do you predict for N=200 at T=4? Will you register that prediction before running it?

### Red pen

- **Title.** Much better: it names the contribution. Keep it.
- **Abstract.**
  - "because the maps' memory carries the body…" → "we suggest the maps' memory…". The claim is untested (W1).
  - "does not help (52%)" → give the paired culminated share (−5.0, CI −9.1 to −0.9). A reader deserves the continuous number first.
  - "rises roughly as √h in the body's hop diameter" → "grows sublinearly with mean hop eccentricity, which rises with N".
  - "tolerates 5% … pairing error" → "shows no detectable loss (±9 points)".
- **Introduction, contributions.**
  - "what decides the outcome is which robots…" is a mechanism claim; soften it as above.
  - "tested on held-out body shapes" → "held-out loss levels".
  - Five contributions is two too many for ANTS. The fifth (buildable starting point) is not a research contribution; fold it into the text.
- **Related work.** "Related work to spark ideas" is the wrong register for a full paper; call it "Related work". The neighbour-by-neighbour delta paragraph is good, so keep it.
  - *Dictyostelium*-inspired robotics is still missing. I respect the refusal to cite from memory, but a library search is the standard, not an omission note in RESPONSE.md.
- **Sec. 4.**
  - "Ours is a teardrop because… we flag it rather than claim it" appears verbatim in both Sec. 4 and Appendix B. Keep one.
- **Sec. 6.2.** The degraded-map warning is excellent. Move it up to be the first sentence of the paragraph.
- **Sec. 6.4.**
  - The Fig. 5 caption explains the rise at low rates by slug break-up. The same break-up corrupts your h (W4). Connect the two.
- **Sec. 7.**
  - "Because that threshold is arbitrary…": add that the 5 r front criterion is close to implied by the trigger (W3).
  - "So the map contributes membership with memory, and that is what the life cycle needs" → "…is our leading hypothesis; Sec. X tests it".
  - "own maps lead at 50% and 70%": 10 against 8 is not a lead. Report the discordant pairs or delete it.
- **Sec. 7.1.**
  - "Hears while driving" is the best experiment in the paper. Promote the three-level hearing result to a figure.
- **Sec. 9, Conclusion.**
  - "about three runs in four" rests on the 0.5 knife edge; lead with "59% of robots culminate, against 25% on touch".
  - "the assumption the simulated cycle leans on most" → "the most consequential of the eight conditions we tested".
- **Code.**
  - `numbers.tex` still holds `\scaleRtwo` (0.89) and `\scaleSlope` (0.79), which no current code writes. `write_numbers` keeps stale macros (`plot.py:573`). Purge them, so that "every number regenerates" stays true.
  - `knee()` still returns None silently (`plot.py:208-211`).
- **Hardware.** The battery estimates ("1.4 h", "50 minutes") are labelled unmeasured. Good. Keep that label until there is a bench number.

### What would make me proud

- One headline sentence that survives every reviewer: "Contact-gossiped maps raise the culminated share from 25% to 59% (paired Δ 34 points, CI 27–40) over touch-only steering, and an exact-geometry oracle does not improve on them." Then a separate, *tested* sentence on why.
- A mechanism section built from two single-variable ablations, memory (`ttl`) and freshness (held oracle), that predicts the oracle result instead of explaining it afterwards.
- An h exponent measured on an intact body, with a CI and a pre-registered N=200 prediction that the run confirms or refutes.
- A site, README and paper that cannot disagree, because all three read the same `numbers.tex`.

You took last round's criticism seriously and answered it with experiments rather than adjectives. That is the habit I most want to see. The remaining gap is narrow: stop the abstract from explaining what the experiments have only measured.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | Core maps-vs-touch claim is fully supported, but the abstract states an untested memory mechanism, misnames and overstates the √h result, and the site still carries contradictory v2 numbers. |
| A2 | Statistical and experimental rigor | 7 | Paired designs, McNemar, CIs, threshold sweep and failing controls are now in place; remaining gaps are the knife-edge success metric, a non-pure oracle (freshness), h measured across broken bodies and no equivalence margins. |

---

## 2. Reviewer 2 (Hostile expert)

*Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points.*

**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

### Summary

Simulated disk robots run a scripted life cycle: starve, relay clicks, stream into a mound, turn "slug", crawl to a lamp, culminate and disperse. Each robot builds a private map of its body from compass-tagged contact lists, which are gossiped only to touching robots. The headline result: life cycles succeed in 72% of 40 runs on these maps, 2% with touch-only steering, and 52% with an exact-position oracle. The paper also gives a message-rate law, f* ∝ h^0.54 T^−1.09.

The revision is substantive. Several shortcuts I raised last round are gone. But my probes show that the benchmark does not need the collective machinery it is meant to showcase. A robot that just drives at the lamp does better on the paper's main continuous endpoint. The headline also runs at a message rate the paper says the hardware cannot carry. At the rate it proposes for hardware, the cycle loses ground.

### Strengths

- The response is mostly honest. Paired McNemar tests and a threshold sweep replace the unpaired CIs. Degraded maps now visibly fail Table 2 (45% body share). The 0.25 Hz "faster slug" I reported last round is now in the paper as a warning.
- Channel fixes are real. Pairing errors persist and name robots within 6 r (`sims/v4-relay-cycle.html:373`). Messages follow the paired ID (l.412). The brain receives a frozen `BRAIN_P` with no N (l.348, l.406).
- Committed results reproduce: N = 50, seed 11, default gives culminated 0.48, success false, matching `cycle_outcomes.json` exactly.

### Weaknesses

1. **[critical] The task can be solved without the collective, and does better that way.** Every robot reads the goal bearing from its own light sensor (`observe()`, l.382). I added one flag to a scratch copy (`photo`): starving robots drive straight at the lamp and stop when packed, with the relay off. Everything downstream is unchanged. Over the same 10 seeds at N = 50, paired with the committed default:

   | Arm | Success | Culminated share | First culmination |
   | --- | --- | --- | --- |
   | Own maps (committed) | 8/10 | 60.4% | 143 s (median) |
   | Lone phototaxis, no relay | 7/10 | **87.2%** | **63 s** |

   The paired gain in culminated share is +26.8 points (95% CI ≈ +16 to +37). All three phototaxis "failures" culminated 80–90% of the swarm. They fail only the 5 r front test (fronts at 6.9, 8.2 and 10.1 r), and 8/10 pass at 7 r. The limitations admit a lone robot "gets there faster" (tex l.365) and that BEECLUST is unrun. My probe shows the problem is larger than speed. On the paper's own endpoint, the relay, mound, slug and migration make things worse than having no collective at all. Caveat: this arm still uses the map-based onset and culmination triggers.

2. **[critical] The maps are not "built only from contact".** Every edge bearing is θ_ij = ψ̂_i + k_ij·π/4, read from a global compass (tex Eq. 3; tex l.239: "a shared compass frame means only positions … need solving"). Earth's field is a global reference shared by every robot. It is what lets the maps compose without solving for orientation, which is the hard part of the cooperative-localization problem the paper cites. Compass degradation is tested only on a preformed slug (COM error 2.25 r at 5°/√s). The life-cycle robustness table (Table 7) has no compass condition. `hardware/DESIGN.md:148` itself warns that bias is "much more near motors and steel tables", and a robot in a 50-robot mound sits next to many motors.

3. **[major] The headline runs at a message rate that cannot be built, and the proposed budget was never tested.** The default is 5 Hz, or 11.1 kB/s per robot. Sec. 6.2 concedes this is "more than a low-cost radio … carries", and `DESIGN.md:150` agrees, while `DESIGN.md:152` still calls it "well within ESP-NOW's throughput". The hardware budget is ≈ 0.91 Hz, sent as broadcasts of changed entries. That budget never appears in a life cycle. I ran 1 Hz at N = 50 over 10 seeds, still with per-contact unicast, which is cheaper on loss than the proposed broadcast:
   - success was 5/10 against 8/10 (3–0 discordant);
   - culminated share fell 11.8 points (CI ≈ −23.5 to −0.1).

   The paper's 0.5 Hz arm gives 28%. The conclusion that the law "gives hardware a budget" is therefore untested where it matters. A broadcast design also turns "messages travel only to robots the sender is touching", the stated novelty delta (tex l.90), into a receiver-side filter on a shared radio medium.

4. **[major] The finite lamp range is a no-op at half the sizes.** The arena scales with N (`build()`, l.357), and the lamp sits 6 r from the right wall. By my computation, no point of the N = 20 arena is beyond 60 r: the farthest is 50.5 r. At N = 35, 9% of the arena is out of range; at N = 50, 25%. The committed data agree. At N = 20, "unlimited light range" and the default have **zero** discordant pairs over 20 seeds (Table 7: +0 ± 0). Interior robots in a packed mound also read the lamp, because occlusion is not modelled (RESPONSE S1 "not done"). The "at-site" flag (I ≥ 0.5 after 8-level rounding) fires exactly when d ≤ 5.32 r. It is a calibrated proximity sensor for the goal disc.

5. **[major] The oracle results do not support the interpretation drawn from them.**
   - `oraclepos` gives the *true current* positions of every ID in the robot's map (l.400). That includes the 8% spurious members, robots that have already left. Sec. 4.1 ("Runaway breakaways") says that counting departed robots drags the COM and triggers a cascade. That is a plausible reason this oracle does worse. It is my hypothesis and I did not test it. Either way, "geometry is not the bottleneck" does not follow.
   - The "membership with memory" story rests on the touching-component oracle. Its failure is plausibly a timer artefact. The give-up rule `(oracle ? oracle.n : m.en) <= 1 && act === 0 && lost > 3` (l.250) fires after 3 s out of contact with the oracle. With maps, stale entries keep `m.en > 1` for up to T = 4 s longer. Nobody tested a matched-timeout oracle.

6. **[major] The "touch only, no map" control is mislabelled and untuned.** It replaces only the steering COM (l.255). Slug onset (`m.en ≥ nmin`), the culmination trigger (`m.esh`), the give-up rule and the stalk/spore role (l.150) all still read the map. Table 5 and the README nonetheless say "no map". The control reuses Eq. 1 constants, which are defined in blob radii, with a "blob" of n+1 contacts. That is a strawman, not a competent map-free controller. Its one success (N = 35, seed 44) is a degenerate run that succeeds identically in **all five** arms. There, the first culminating body is 2 robots and no slug of ≥ 3 ever formed.

7. **[major] "Success" is mostly recruitment, and the "slug" is a minority.**
   - The `failNoArrOnlyOwn` macro is 0: arrival never fails on its own.
   - In own-map successes, the first culminating body is a median 26% of N, and as little as 3%. N = 50 runs average 2.6 slugs; N = 80 runs average 3.9.
   - From `migSpeed` and the times in the committed JSON, I estimate that 4 of 28 own-map successes involved under 6 r of travel.
   - `migSpeed` reaches 59× wheel speed (`\migOwn` = 3.04). That metric is broken; the paper does not use it, but `numbers.tex` still exports it.

8. **[major] The statistics are adequate for direction, not for the words used.**
   - "Tolerates 5% pairing error and 60% message loss" (abstract) is a failure to reject with 20 seeds and CIs of ±8–9 points, with no equivalence margin. At N = 20 with 5% pairing error, success drops from 12/20 to 9/20 (5–2 discordant).
   - The default success rate also moves with the seed set: 13/20 and 12/20 in Table 7, against 72% pooled in the headline.
   - The paper makes six comparisons against own maps and corrects for none of them.
   - The knees use 5 seeds and have no CIs (RESPONSE M4, "not done").

9. **[major] The scaling contribution is overstated.** Contribution 3 says "tested on held-out body shapes" (tex l.69). Sec. 6.3 admits the shapes relaxed to round, with h at 8.2–8.6 against 8.3, and that log N fits as well as log h (R² 1.00 both). So "√h in the body's hop diameter" (abstract) is not identified: h and N are confounded. Fig. 5's caption also concedes that completeness *rises* when the slug fragments at low rates. The knee metric can therefore be met by breakup, which is the same pathology as last round's speed metric.

10. **[major] The novelty rests on a combination of known parts, and the closest neighbours are still missing.**
    - Added: BEECLUST, pulse-coupled oscillators, cockroach aggregation and cooperative localization.
    - Still absent (from memory, unverified): emergent taxis of a connected swarm toward a beacon (Bjerknes, Winfield and Melhuish, ~2007; the alpha algorithm); coordinated phototaxis of physically connected swarm-bots (Baldassarre et al., ~2007); consensus-based distributed centroid estimation (Olfati-Saber and Murray, 2004; Aragüés et al., ~2012), which gives the COM with O(1) state instead of flooding O(N) link-state; hormone-inspired control in self-reconfigurable robots (Shen et al., ~2002).
    - *Dictyostelium*-inspired robotics is still uncited (RESPONSE M6, "not done").
    - The paper concedes "each ingredient has precedent" (tex l.90).

11. **[minor]**
    - Deafness keys on the robot's own commanded speed, and rotation adds only `0.01·|w|` (l.410). A robot spinning at 60°/s therefore "hears", and neighbours' motors never mask clicks. Only the nearest click is heard, with no masking or echo.
    - The appendix tail-lag figure, the hardware diagrams and the video are from v1/v2.
    - The slug is still the wrong shape, and interior robots brake.

### Requests for the next version

1. Make a BEECLUST or lone-phototaxis baseline the primary comparison. Define a task the collective must win, such as an occluded lamp, clutter or pushing (W1).
2. Run the headline life cycle at the proposed hardware budget: broadcasts of changed entries at about 1 Hz, with airtime and collisions modelled (W3).
3. Add life-cycle arms with compass bias of 15–30° and spatially correlated magnetic disturbance (W2).
4. Make the lamp range bind at every N, for example by fixing the arena-to-range ratio, and add occlusion (W4).
5. Add two oracle variants: current members only, and one with a matched give-up timeout (W5).
6. Build a genuinely map-free control that is tuned in its own right (W6).
7. Report equivalence tests with stated margins, use ≥ 30 seeds for robustness claims, and give bootstrap CIs on the knees (W8).

### Questions for the authors

1. If lone phototaxis culminates 87% of the swarm in 63 s, what does the slug add on this benchmark?
2. Why does the abstract say "built only from contact" when every map bearing comes from a global compass?
3. Why is the headline run at 5 Hz if Sec. 6.2 says no low-cost radio carries it?
4. Does `oraclepos` count robots that have already left the body? What does it give if restricted to current members?
5. How do you reconcile `DESIGN.md:150` with `DESIGN.md:152`?

### Why this should not be accepted

1. **The benchmark does not need the mechanism (W1).** A non-collective phototaxis patch beats own maps by about 27 points of culminated share and culminates more than twice as fast.
2. **The central claim, "maps built only from contact", is false as stated (W2).** The maps depend on a global compass frame that the life cycle never stresses.
3. **The results hold only at an unbuildable message rate (W3).** At about 1 Hz, success falls from 8/10 to 5/10.
4. **The hardware-honest channels are partly cosmetic (W4).** The lamp range changes nothing at N = 20, and occlusion is absent.
5. **The mechanistic story is unsupported (W5, W6).** The oracle and touch-only arms are confounded, so "membership with memory" is an interpretation, not a finding.
6. **The novelty is a combination of known parts, and its nearest neighbours are uncited (W10).** The scaling law cannot separate h from N (W9).

### What it would take to change my mind

- On a task where lone phototaxis or BEECLUST fails, own maps clearly beat that baseline.
- The headline survives about 1 Hz broadcast gossip with airtime modelled, and compass bias of ≥ 15°.
- Oracle and no-map controls change one variable each. With those controls, the "membership with memory" mechanism still stands.
- The related-work section names emergent taxis, swarm-bot phototaxis and consensus centroid estimation, and the stated delta survives them.

*Probes:* I ran these on a scratch copy at `/tmp/scratch1-reviewer2/repo`. I added a `photo` flag in stage 1 of `makeBrain()`: drive along `m.light`, and stop when touching with gap < 3. Conditions were `photo: {photo:1, relay:0}` and `hz1: {mhz:1}`, run as `v4cycle` with N = 50 and seeds 11–110. Rows are in `/tmp/scratch1-reviewer2/probe_rows.jsonl`. Pairing, arena geometry and discordance analysis were Python on the committed JSON. I did not run `test_contract.mjs` this round.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 4 | Lone phototaxis beats own maps on culminated share; headline needs a 5 Hz rate the paper calls unbuildable (1 Hz: 8/10 → 5/10); global compass and every-robot lamp bearing unstressed. |
| R2 | Novelty and positioning | 5 | Key neighbours added, but delta is "the combination"; emergent taxis, swarm-bot phototaxis, consensus centroid estimation and Dictyostelium-inspired robotics still missing. |

---

## 3. The Champion (Ally reviewer)

*Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review.*

**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

### Summary

Disk robots with an 8-sector touch skin, two microphones, a lamp sensor and a compass run the *Dictyostelium* cycle: feed, starve, click relay, stream, mound, slug to a lamp, culminate, and a stalk/spore split. The technical core is the contact-gossiped body map (Sec. 6.1). Each robot publishes its contact list with compass bearings and passes entries only to robots it senses touching it. From those entries it lays out a private map with BFS plus Gauss–Seidel, and reads off the COM and size that steer the slug. The headline results are these:

- **Maps beat touch-only steering.** 29/40 runs succeed on maps against 1/40 when steering uses touch alone (28 vs 0 discordant pairs; culminated share −33.8 pts, CI −40.2 to −27.4).
- **Exact positions do not help.** 21/40 succeed with them, and the culminated share is −5.0 pts (CI −9.1 to −0.9).
- **Membership oracles lose.** Oracles that change membership instead of geometry score 3/40 and 19/40.
- **Knee scaling.** The rate knee scales as h^0.54 T^−1.09 and predicts held-out loss levels within 5% on average.
- **Hardware stress.** In the life cycle, hearing is the binding hardware assumption. Pairing error is not.

What I checked:
- `node experiments/test_contract.mjs` passes, including the negative control.
- `python3 experiments/plot.py` on a scratch copy regenerates `paper/generated/` byte for byte (`diff -rq` is empty).
- I re-analysed `cycle_outcomes.json` and `cycle_robust.json`.
- I ran one new 20-run probe of the paper's central interpretation (Strength 2).

### Strengths

1. **The paper now has a control that can fail, and the map passes it.** Last round the map was praised but not tested (iter_00 meta, point 2). The `nomap` arm (`v4-relay-cycle.html:255`) changes only the steering signal. Onset, culmination trigger and give-up stay the same, so it is a one-variable ablation. The effect is large and holds whatever bar you set. I re-scored the committed runs and added a second condition: the first culminating body must also hold ≥20% of N. Under that rule own maps score 18/40 and touch-only 0/40. At ≥33% it is 10 vs 0. This is the paper's best result. It does not depend on the arbitrary success threshold.

2. **"Membership with memory, not geometry" is a real, transferable insight, and it survives a sharper test than the authors ran.** Sec. 7 argues that the map's value is remembering which robots belong to the body. To test this inside the geometry, and not only through the give-up rule, I made a scratch variant of the exact-position oracle (`posc`). It computes the true COM over only those map members that are currently in the robot's touching component. It keeps the map's full member count, so give-up and the size estimate are unchanged. On N = 35 and 50, 10 seeds each, paired with committed runs:
   - `posc` succeeds in **2/20**, against 17/20 on own maps and 11/20 with `oraclepos`.
   - Its culminated share is −26.0 ± 7.2 pts against own maps.
   - Retention is 0.45, against 0.91 on own maps.

   So the COM itself must include robots that are briefly out of contact. This is unpublished scratch evidence, from my patch to `sims/` in `/tmp/scratch1-champion/`. It strongly supports the authors' story, and it turns a hypothesis into a mechanism. Designers of any gossip-based collective estimator could reuse it: hysteresis in membership is a feature.

3. **The scaling section is now honest and useful.** The free fit replaces the v2 "h/T law", and √h/T is preferred with stated R² values. The 1/(1−p) factor is tested on held-out loss levels (Table 4: 0.83 vs fit 0.85 at 0% loss, 1.52 vs 1.38 at 40%). The h–N collinearity is stated, and so is the failed attempt to break it with elongated blobs (Sec. 6.4). It gives a hardware airtime budget (≈0.91 Hz for 50 robots, 4 s lifetimes) that a builder can use.

4. **Hardware honesty became a result.** In Table 7, the deaf-while-driving model plus listening pauses gives a quantitative finding that is useful beyond this project: deafness without pauses drops N = 20 to 1/20, and pauses recover most of it. Pairing error at 5% moves culminated share by +1 ± 8 and −1 ± 9 pts. The paper says it rests most on hearing, and that is what the data show.

5. **Reproducibility is exemplary for the venue.** Every number is a generated macro and the contract is test-checked. The response document says plainly what was *not* done (S6, bootstrap CIs, Dictyostelium-robotics citation).

### Weaknesses

1. **[major] "Succeeds" mostly means several small slugs, not "a swarm" moving as one.** The title and abstract say body maps "steer a robot swarm through a slime-mold life cycle". `jobs.mjs:176` defines success as: the first culminating body's front is within 5 r and ≥50% of robots culminate *at any time, in any body*. The first culminating body is small:
   - In the 29 successful own-map runs its share of N has median ≈0.23, and five are under 0.10 (my re-analysis of `bodyFrac`).
   - Only 6/40 runs have a first body ≥50% of N.
   - Slugs per run rise to 2.6 at N = 50 and 3.9 at N = 80 (Table 5).

   This is disclosed in Table 5, Fig. 3 (right) and open question 4. It is not in the abstract or conclusion, and the teaser (Fig. 1, "Slug" panel) shows a slug of roughly a quarter of the swarm without saying so. The comparison claims survive this (Strength 1). The narrative claim "steer a robot swarm" does not, at the strength stated.

2. **[major] The conclusion's "about three runs in four" uses the more favourable of two samples.** `cycle_robust.json` reruns the default on SEEDS20. Its first 10 seeds reproduce `cycle_outcomes.json` exactly (I checked 20/20 runs). On the 10 fresh seeds per size, own maps succeed in 6/10 at N = 20 and 5/10 at N = 50. Pooled over every distinct own-map run, the rate is 40/60 = 67% (Wilson 54–77%). "About two runs in three" is the honest headline (`slugbot.tex:380`).

3. **[major] The strongest result is in Section 7, after four sections of setup.** Readers meet the following before the maps-vs-touch result: the contract, the v1-era slug section (Sec. 4, which itself points to an appendix measured "in an earlier, idealized simulation"), a "Lessons" list tagged v2/v3, the full life cycle and the biology table, the map math, map quality and scaling. For ANTS/DARS, the paired control result is the paper. It should come straight after the map is defined.

4. **[minor] The exact-position oracle is significantly *worse* on culminated share, and the paper half-says this.** The CI is −9.1 to −0.9, which excludes 0. "If anything slightly worse" (Sec. 7) understates a CI that excludes zero, while McNemar p = 0.077 does not. State both plainly. My probe in Strength 2 rules out one explanation: departed members dragging the COM is not why the oracle loses, because dropping them is far worse. That narrows open question 3.

5. **[minor] There is no external baseline, so the contribution reads as internal.** BEECLUST is named as "the obvious baseline" (Sec. 9) and not run. The paper makes no functional claim against it, so this does not block the comparative claims. It does limit how widely ANTS readers will cite the work.

6. **[minor] The self-framing undersells the work and conflicts with the target venue.** "This is a perspective, not a result" (abstract) is out of place in an ANTS/DARS full paper that now has paired experiments with CIs. The first-page footer "Perspective v3 (recursive review, iteration 01)", the v1/v2 history in the Introduction and the version tags in Sec. 4.1 add noise for a reader who is new to the project.

7. **[minor] Fig. 3 invites the per-N reading the text disclaims.** The bars by N with n = 10 Wilson intervals (Fig. 3, left) look like a trend (60/90/80/60). Sec. 7 correctly says not to read one. A pooled paired-difference panel would carry the claim better.

### Requests for the next version

1. In the abstract and conclusion, report the first-body share and the number of slugs next to the success rate. Either add a body-size condition to Table 6, or say "at least half the swarm culminates, usually in two to four bodies".
2. Replace "three runs in four" with the pooled 40/60 figure, or report both samples.
3. Move Sec. 7's maps / touch-only / oracle comparison to directly follow Sec. 6.1. Move "From blob to slug" and the Lessons list to the appendix or a short "design notes" box.
4. Add one oracle with membership memory: the true touching component, unioned over the last T seconds. This is the clean test of "what the body is matters more than where it is", and it costs one condition (40 runs).
5. Decide the venue framing. For ANTS/DARS, drop "not a result" and the iteration footer.

### Questions for the authors

1. In successful runs, do the later culminating bodies reach the lamp independently, or are they fragments of one slug that split during migration? `maxSlugs` cannot tell these apart.
2. The touch-only arm still uses the map for onset, culmination and give-up. How does it do if those also become local, for example culmination when the robot itself is lit? Is that comparison worth reporting as a second, stricter control?
3. `oraclepos` is worse on culminated share with a CI that excludes zero. Have you looked at per-robot COM jump magnitudes in the two arms? The "smoothing" hypothesis predicts larger jumps for the oracle.

### The case for acceptance

The swarm-robotics literature has many aggregation rules and many localisation schemes. This paper supplies a clean, cheap primitive connecting them: **a body map built from who-touches-whom-at-what-bearing, gossiped only along the contact graph it measures**. It shows, with a paired control, that the primitive is necessary for a collective to hold together through migration. The most interesting finding, and the one the paper should lead with, is that the map's value is not accuracy. Exact positions do not help. A COM that keeps briefly lost members helps a great deal, and my `posc` probe shows that removing them from the COM collapses success from 17/20 to 2/20. The map's lag is doing useful work. That message carries over to Kilobot-style self-assembly, modular robots and any gossip-based estimator in a body that keeps reshaping.

The supporting pieces lift this above a demo:
- a message-rate law with held-out validation and a stated confound;
- a sensing contract enforced by a test with a negative control;
- hardware stress tests that change the paper's conclusions (hearing, not pairing, is the risk);
- a repository in which every number regenerates.

The authors also did the harder thing last round. They added controls that could have sunk the story, and they reported a negative oracle result instead of hiding it. That is the behaviour a venue should reward. The remaining problems are mostly about how results are stated, not whether they are true, so they can be fixed in a revision.

### Fixes that get this over the line

1. **State the fragmentation in the headline (text only).** Abstract: "...succeed in about two runs in three (40/60), meaning at least half the swarm culminates, usually as two to four slugs. Steering on touch alone, 1/40 succeed." This removes the one overclaim a hostile reviewer will find first.
2. **Lead with the control (restructure, no new runs).** Order: contract → map → *maps vs touch-only vs oracles* → scaling → hardware stress → life cycle and biology table. Move v1-era material to the appendix.
3. **Run the membership-memory oracle (one condition, about 40 runs).** If a windowed touching-component oracle matches own maps, the paper has a mechanism, not a hypothesis. My `posc` probe suggests it will.
4. **Add a body-size column or condition to Table 6 (re-scoring, no new runs).** Own maps lead touch-only 18–0 even when the first body must be ≥20% of N. Showing this pre-empts the fragmentation objection.
5. **A BEECLUST arm is optional for this paper.** Name it as the next experiment rather than an omission. The comparative claims do not need it.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 7 | Contact-gossiped map with "membership memory over geometry" is a real, transferable result backed by a one-variable control (29 vs 1/40), but the "swarm" headline overstates what is mostly multi-slug fragmentation, and there is no external baseline. |
| C2 | Clarity and narrative | 7 | Clear prose and generated tables, but the strongest result sits in Sec. 7 behind v1-era material and version history, and Fig. 3 invites a per-N reading. |

---

## 4. The Builder (Industry engineer)

*Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off.*

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about readiness for the real world, not whether the paper would pass academic review. I build small robots, firmware and cheap sensor boards. I skipped the math I couldn't follow and checked what I could run or count. Title paraphrased from the abstract; I judged content only.*

### Summary

Wheeled mecanum robots, about 200 mm across, with a Velostat bumper ring, an ESP32-S3, two microphones, a compass and four light sensors. They run a *Dictyostelium*-style life cycle: they starve, relay clicks, stream into a mound, build body maps from contact lists, crawl to a lamp as a slug, then form a stalk and spores. BOM: $121 for the camera-assisted build, $164 decentralized (`hardware/bom.csv`, unchanged since v2).

Last round I said three simulated channels were easier than the hardware would be: hearing while driving, radio airtime and light. This round fixes the worst of them properly. Microphones go deaf above 30 mm/s, and the brain stops to listen (`sims/v4-relay-cycle.html:378`, brain lines 236–243). The headline cycle runs with that model (paper Sec. 7.1, Table 7). Last time a deaf robot that never paused killed the cycle. Now robots pause to listen, and the cycle survives with a cost: 12–13/20 successes against 17/20 with ideal hearing. That's the fix I asked for, and the paper reports the cost honestly. Pairing error is now persistent per contact, names a nearby robot, and is tested in the life cycle. Robots boot with a compass bias. The lamp has a range limit. I re-ran four more hardware stresses at N = 20 (below), and the cycle tolerated each one.

What hasn't moved: **nothing has been built or bench-tested, in three iterations.** The radio is still simulated as an unlimited unicast link with i.i.d. loss, at a default rate the authors' own arithmetic says the radio can't carry. The design doc has gone stale against the paper in places. The model is now close to honest, but the build path is still all on paper.

### Strengths

1. **Stop-to-listen is in, and it's the default.** `deaf: 0.3` r/s, `wmove: 2`, `wlisten: 1.5` (`v4-relay-cycle.html:289`). Robots move for 4 s after a pulse, then hold still (`:236–243`). Table 7 reports all three hearing variants on paired seeds: hearing while driving 17/17, deaf with pauses 12/13, deaf with no pauses 1/8 (`tab_robust.tex`). The paper's conclusion calls hearing on the move the assumption the cycle leans on most. That is the sentence I'd want a hardware team to read first.
2. **Pairing error is modelled the way it would actually fail.** The wrong ID is drawn from robots within 6 r and persists for the whole contact, and messages follow the wrong ID (`:371–375`). With 1–5% error, the culminated share stays within its paired CI at both sizes (Table 7).
3. **Compass bias exists, and DESIGN.md now has a calibration bench task.** It gives a 10° pass/fail line and a fallback, aligning robots at boot against a light or a wall (`DESIGN.md:148`). That's a proper spec.
4. **The airtime problem is admitted with numbers.** DESIGN.md:150 and paper Sec. 6.1 ("Cost") both say 50 robots at 5 Hz put several Mbit/s on one channel. Both propose a budget a radio can carry: broadcast changed entries at 1–2 Hz.
5. **Reproducible.** My reference runs match committed `cycle_outcomes.json` exactly at N = 20 (6/10, culminated share 0.555). Run times fit the battery: the median time to culmination is 126–132 s with listening pauses (`cycle_robust.json`, my computation), against an estimated 50–80 min per pack (`DESIGN.md:71`).
6. **Limitations are honest.** Sec. 9 says the feeding stage is in no reported number, nothing has been measured, and a lone robot reaches the lamp faster than the slug. That last admission matters a lot to an industry reader.

### Weaknesses

1. **[major] Zero bench data, three iterations running.** `skin`, `tnoise`, `tthr` and `brake` are still guesses (`DESIGN.md:185`, paper open question 2). `brake: 0.25` (`v4-relay-cycle.html:290`) sets how much a braked mecanum robot gives way when pushed (`:418–419`), and slug motion depends on it. It's still unmeasured. So are Velostat drift over 1,000 bumps, and click detection range and bearing error with motors on or off. Hearing, the risk the paper now ranks first, comes down to one microphone test that costs about $30 and an afternoon. Build plan step 1 (`DESIGN.md:185`) hasn't changed since v2.
2. **[major] The radio channel in the sim isn't the radio that will be built.** Each message still goes to each sensed contact with independent 10% loss (`:412`), and bytes are counted per contact (`:206`). The default is still 5 Hz (RESPONSE S4: "to keep results comparable"). The paper's own Cost paragraph says a cheap radio can't carry that. So every headline number runs at a comms load the authors agree is unbuildable, and the "buildable budget" (broadcast, changed entries only, 1–2 Hz, 8 s lifetime) has never been simulated in the life cycle. I ran the closest thing the sim allows, `mhz: 1, ttl: 8`, still unicast. At N = 20 on the 10 committed seeds the cycle held up: 5/10 against 6/10, a paired culminated-share change of −3.0 ± 17.8 points. That's good news the authors don't have in the paper. It still isn't broadcast-with-collisions, and N = 50 is untested (I ran out of compute budget). A simple broadcast model would settle it: one frame per robot per period, heard by all contacts, with loss rising with the number of senders in range.
3. **[major] DESIGN.md contradicts itself and the paper.** Line 150 says 50 robots at 5 Hz exceed ESP-NOW's capacity. Line 152 still says the same traffic "is well within ESP-NOW's throughput". Line 169 says "the knee follows the hop-count law of Sec. 6.3", but the paper now says the linear law fails and the knee goes roughly as √h (Sec. 6.4). The header still reads "system design (v2)" (`:1`). Both diagrams are still v1 with the wrong mux pins (`:13`, `:94`), and the paper's Fig. 7 uses them. For a builder, the design doc *is* the deliverable, and right now it disagrees with itself.
4. **[major] Hearing is modelled for the robot's own motors only.** The deaf rule looks at `u.v`, the robot's own speed (`:378`). The paper asks the right bench question: "can a robot detect a click while stopped next to running neighbors?" (Sec. 8). But the sim never charges for neighbours' motors, which are a few centimetres away through a shared foam bumper. Pauses aren't synchronized, so during streaming some neighbours are always driving. Position-hold under shoving (`DESIGN.md:94`) also means a "stopped" robot's motors may be running. Add a deafness term for "any touching neighbour driving faster than 0.3 r/s" and report it in Table 7. Two smaller gaps: the sim still reports only the nearest click, and bearing noise is a constant 10° off-axis (`:379`).
5. **[major] The floor area per N is still not stated (S6, not done).** `build()` uses 90 r² per robot (`:353`). That's 18 m² for 20 robots (about 5.4 × 3.4 m) and 45 m² for 50. The camera arena in DESIGN.md:55 is 3.8 × 2.4 m, which holds about 10 robots at sim density. The build plan wants 10–20 robots for the first slug (`:190`). Either the first demo packs robots more densely than anything simulated, or the camera and room in the doc are wrong. Table 7 also shows the arena interacting with sensor range: at N = 50, an unlimited lamp range takes success from 13 to 18 of 20, because a 6 m lamp can't be seen from parts of the 8.5 m arena.
6. **[minor] The light model is better but still generous.** The range is 60 r (6 m), but bearing noise is a flat 10° anywhere inside it, with no occlusion by neighbours (`:382`). Four phototransistors 100 mm off the floor, in a room with ceiling lights, won't read 10° at 5 m. Credit where due: I cut the range to 30 r and raised the noise to 30° at N = 20, and the cycle still got 6/10 (paired Δ −7.5 ± 20.2 points; not exactly seed-paired, because the change shifts the RNG stream). Light may not be the risk at N = 20. At N = 50 it plausibly is, per Table 7.
7. **[minor] Contact pairing still has no mechanism.** The sim pairs instantly at contact onset at no cost. DESIGN.md:158 still says only "I felt contact on sector k at time t". My question from last round, how a contact that has persisted for 60 s gets re-confirmed, is unanswered. The good news is the tolerance: at 15% error (my run, N = 20) the cycle got 5/10, paired Δ −9.0 ± 14.5 points. So a crude onset-matching scheme might be enough. That's worth saying in the paper, because it lowers the bar for the radio design.
8. **[minor] Assembly still doesn't scale.** It's hand-wired protoboards with no custom PCB (`DESIGN.md:90`). That's fine for 3 robots and painful for 20.
9. **[minor] README:20 calls the channels "hardware-honest."** "Hardware-motivated" is the truthful word until anything is measured. The paper itself says "best guesses … not measurements" (Sec. 9).

### Requests for the next version

1. One bench sheet with any real number: a Velostat force-vs-ADC curve for one sector, a braked-mecanum push test, and click detection with the robot's own motors running, and also with neighbours running. All three come from one robot plus one motor rig.
2. Simulate the buildable radio: broadcast once per period, changed entries only, at 1–2 Hz. Either make it the default, or add it as a Table 7 row at N = 20 and 50.
3. Add a row for neighbour-motor deafness, plus rows for the stresses I ran (compass 15°, pairing 15%, light 30 r / 30°), at N = 50 with 20 seeds.
4. State the floor area per N in metres, and either fix the camera arena or test a denser start.
5. Bring DESIGN.md up to date: lines 1, 13, 94, 152, 169, and redraw both diagrams.

### Questions for the authors

1. How will a persistent contact be re-paired after a dropped radio frame or a brief gap?
2. At N = 50, does the cycle survive the 1 Hz / 8 s broadcast budget?
3. How loud is an INMP441 pair next to two running N20 neighbours, through foam? Is 1.5 s enough time to listen?
4. What room will hold 20 robots at 18 m², and which camera covers it at about 2 mm/px?

### Will it fly?

| Component | Verdict | Why |
| --- | --- | --- |
| Chassis, N20s, mecanum, DRV8833 | Yes | 4.7× speed headroom (`DESIGN.md:17`). Pushability and roller wear are unmeasured; budget spare wheels. |
| Velostat ring | Probably | The baseline-tracking plan is right, and the microswitch fallback is in the BOM. Start with the switches if calibration stalls. |
| Power and battery | Yes | Protection is required (`:75`). A cycle takes about 2–3 min against roughly 50 min of battery. |
| ESP32-S3 + ESP-NOW | Yes at 1–2 Hz broadcast; no at the sim's 5 Hz unicast | The budget is in the doc, but not in the sim (W2). |
| Contact pairing | Risky but forgiving | No mechanism yet, but the cycle tolerates 5% (Table 7) and plausibly 15% (my run). |
| Mics + buzzer relay | Plausible with stop-to-listen | Now modelled for the robot's own motors. Neighbours' noise is the open question (W4). |
| BNO085 compass | Plausible | 15° static bias tolerated in my N = 20 run. Calibration task is in the doc. |
| Phototransistor lamp | OK at 3 m, doubtful at 6 m | Tolerant at N = 20 (my run). The range limit bites at N = 50 (Table 7). |
| Camera oracle | ≤ 10 robots | Arena size (W5). |
| Hand-wired protoboards | ≤ 5 robots | Needs a carrier PCB. |

**Bottom line.** A 3–10 robot camera-assisted demo of the touch rules (build steps 1–4) is buildable today from this BOM. The decentralized cycle is now *plausible*: the sim tolerates every single hardware stress I or the authors tried at N = 20. But "plausible" rests on zero measurements, and on a radio and a hearing model that are each one step easier than the real thing.

### Where this could make money or make noise

1. **Museum or outreach table (best near-term bet).** Fifteen to twenty robots that starve, pulse orange, stream, crawl to a light and burst into "spores" make a great 3-minute show, and a cycle really does take about 2–3 min. It needs smaller robots (r ≈ 50 mm, so 20 fit on about 5 m²), auto-docking for charging, and kid-proof bumpers. Small additions: an "attract mode" and a fixed-length show cycle.
2. **Swarm-robotics teaching kit.** A sandboxed `makeBrain()` plus a contract test, with a C++ port that replays recorded observations, is a nice "write it in the browser, flash it to the robot" loop. It needs a carrier PCB, a $60–80 variant (cheaper IMU, differential drive if the rules allow), and the replay test actually shipped (still open question 7).
3. **Infrastructure-free cohesion for packed robots (long shot).** The real finding is that membership with memory, not geometry, holds a body together. That could matter for robots in places where vision and RF are poor. Nothing here shows a task yet; the paper says so. A collective push through clutter is what would get industry to call.

### Small additions with big payoff

1. **A one-sector bench video** (force curve plus a push test) on the site. It's the most convincing single thing for a hardware audience.
2. **A broadcast radio mode in the sim** (W2): about 20 lines in `step()`, and it closes the biggest remaining sim-vs-hardware gap.
3. **A modulated IR beacon instead of the lamp.** A 38 kHz LED array plus TSOP-style receivers is robust to ambient light for a few dollars (common practice, from memory), and it lets the lamp range become a spec rather than a guess.
4. **A carrier PCB** with sockets for the DevKit, two DRV8833s, the mux, the expander and the buck. That turns 20 robots from a soldering marathon into an afternoon of assembly.
5. **Put my four stress rows into Table 7.** They are good news for the build, and they are cheap to run.

*Commands run:* copied the repo to `/tmp/scratch1-builder/repo`; `/tmp/scratch1-builder/sweep.mjs` ran `v4cycle` at N = 20 on seeds 11–110 with overrides `{mhz:1,ttl:8}`, `{lrange:30,ln:30}`, `{yb0:15}` and `{pairerr:15}` (results in `/tmp/scratch1-builder/out_20.json`). Success: ref 6/10, radio 5/10, light 6/10, compass 7/10, pairing 5/10. N = 50 was not run.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 6 | Deaf-while-driving, lamp range, persistent nearby pairing errors and compass bias are now modelled and stress-tested, but the radio is still per-contact unicast at an unbuildable 5 Hz default, and hearing ignores neighbours' motors. |
| B2 | Path to a physical build | 5 | Credible BOM, pin plan and power budget, but zero bench data after three iterations, a design doc that contradicts itself and the paper, v1 diagrams, no floor-area plan and no PCB. |

---

## 5. The Naturalist (Subject-matter expert (Dictyostelium biologist))

*Checks fidelity to the real slime mold and suggests biology worth borrowing.*

**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Major revision · **Confidence:** 4 / 5 (high on the organism; I checked the robotics only where it touches the biology)

### Summary
*Bare `:NNN` references are lines of `sims/v4-relay-cycle.html`; paper lines are given as `slugbot.tex:NNN`.*

The swarm feeds, starves, relays click pulses as an excitable medium, streams into mounds, migrates as a slug toward a lamp, culminates, and splits into a front "stalk" and dispersing "spores". The life cycle runs in the organism's order, and every decision goes through one brain function with a contract test. This iteration fixes most of the factual problems I raised last round. Spores now really do wait for food (`sims/v4-relay-cycle.html:211–212`). Table 3 (`slugbot.tex:189–212`) now says "no" for group-size regulation, "first, not fastest" for pacemakers, and has an honest "tip keeps signalling: no" row. The paper's account of its own biology is now one a biologist can mostly trust.

The weak point is still N2: the biology is mostly not tested for function. The relay ablation (and, indirectly, the listening pauses) are the only biological mechanisms with an outcome attached. None of the ablations I asked for were run (RESPONSE.md S3: "Not done: refractory = 0 and food-trigger ablations"). The feeding stage, germination and the stalk/spore split still appear in no reported number (`experiments/jobs.mjs:137` sets `food0: 0, regrow: 1e9`). So I ran the refractory ablation myself (below). It shows the refractory period does real work, which is good news for the authors and should be in the paper.

### Strengths
- **Food-gated germination is now real.** Dispersed robots set `m.dorm=true` (`:267`, `:273`), do not get hungry, and wake only when `obs.food.here` or a food scent is sensed (`:211–212`). That matches spores, which stay dormant until conditions (bacteria, from memory) favour germination. This answers last round's W2 in code. One side effect is attractive: with no food, the stalk now stays put indefinitely, which is closer to a dead stalk than the old 20 s timer was.
- **Honest table.** The corrected Table 3 rows, and the limitations paragraph (`slugbot.tex:365`) listing reversed slug shape, braking interior, silent tip and unregulated stalk ratio, are exactly what I asked for.
- **Direct culmination in the light is accidentally faithful.** The response notes that "a mound that forms inside the light culminates in the same step it turns slug" (RESPONSE.md, Tests). Real aggregates under overhead light and in dry, low-ammonia conditions can skip slug migration and culminate in place, while darkness and high humidity favour long slug migration (from memory). The paper should claim this as a feature rather than mention it as a test quirk.
- **Stop-and-go chemotaxis.** Robots move for 4 s after each pulse and then hold still until the next wave (`:239–245`). Aggregating amoebae also move in steps, with a burst of directed movement as each wave front passes and little net movement in between (from memory; Alcantara & Monk, 1970s). The robots stop for a different reason (their microphones are deaf while driving), and their duty cycle is high (4 of 6 s, against roughly a third of the period in the organism, from memory). But the pattern is right, and Table 7 shows it matters: deaf robots without pauses succeed in 1/20 and 8/20 runs, against 12/20 and 13/20 with pauses (`tab_robust.tex`).
- **The relay remains the best piece of borrowed biology.** It has a delay, a refractory period, entrainment by the first firer, and bearing taken only from the accepted pulse (`:223–232`). Without relay, success drops from 72% to 12% pooled (`tab_cycle.tex`).

### Weaknesses
1. **[major] Only the relay is ablated by the authors; the rest of the borrowed biology has no measured job (N2).** All outcome runs start starved (`jobs.mjs:137`), so the starvation trigger is never compared with any alternative, and feeding and germination never run. The stalk/spore split, stalk share and stalk lifetime appear in no results file. The limitations paragraph admits the feeding gap (`slugbot.tex:365`), but Table 3 still lists eleven "yes/partly" mechanisms of which one has a control. **My probe** (scratch copy, `/tmp/scratch1-naturalist/`; `jobs.v4cycle` with `over:{refr}`, same 10 seeds as `cycle_outcomes`, default condition) supplies one of the missing controls. I first reproduced N=35 seed 11 exactly (success, culminated 0.54). Then:

   | N | refractory | success /10 | culminated | paired Δ culminated | first slug (s) |
   | --- | --- | --- | --- | --- | --- |
   | 35 | 4 s (default, committed) | 9 | 0.64 | — | 89 |
   | 35 | 1 s | 6 | 0.59 | −4 pts (7/10 worse) | 98 |
   | 35 | 0 s | 5 | 0.44 | −20 pts (9/10 worse) | 224 |
   | 50 | 4 s (default, committed) | 8 | 0.60 | — | 84 |
   | 50 | 1 s | 7 | 0.53 | −7 pts (7/10 worse) | 86 |
   | 50 | 0 s | 2 | 0.35 | −25 pts (8/10 worse) | 194 |

   With no refractory period, aggregation takes over twice as long and the culminated share falls by 20 to 25 points. A caveat: `refr=0` still leaves a 0.3 s dead time while a relay is pending (`fireAt>=0`, `:223`), so this is "almost no refractory period". The paper says the refractory period is why pulses "travel outward as waves and cannot travel back" (`slugbot.tex:168`). This probe is the evidence for that sentence, and it belongs in Table 4/5.
2. **[major] Fates are assigned at the wrong time, so the stalk cannot do the job it has in the organism (N1).** The role is chosen only when a robot enters stage 4, after culmination, from its position on its own map (`:145–150`). In *Dictyostelium*, prestalk and prespore fates are set in the mound, prestalk cells sort to the tip, and the tip then organizes the slug. Here the "stalk" never leads, steers or signals. The realized stalk fraction is neither regulated nor reported. Table 3's "partly" rests on the 20% number alone. This is unchanged from last round and is not mentioned in RESPONSE.md.
3. **[major] There is still no Table 3 row on how the slug is coordinated.** Each robot steers on its own light reading and its own map COM (`:252–262`). In the real slug, the anterior tip steers and the rest follow, coordinated by cAMP waves from the tip. This is the paper's main contribution and also its largest departure from the organism, and it is still not in the table (my W7 last round). The "tip keeps signalling: no" row covers half of it.
4. **[minor] "Pacemakers arise; fastest wins → partly" is still generous.** All pacemakers fire with the same 6 s period (`:232`), so the faster centre can never win. In the organism, centres compete by frequency and the period shortens over aggregation (about 6 to 2 min, from memory). Population-level firing also turns on through a density-dependent transition (Gregor et al. 2010, already cited as `gregor2010onset`), not through a lone cell's timer. "No" would be accurate.
5. **[minor] Several slugs are not a failure in the organism.** A field of amoebae normally splits into many aggregation territories, each making its own fruiting body. The success criterion (≥50% of the swarm culminated and the first body at the lamp, `slugbot.tex:299`) penalizes a biologically normal outcome. At N = 80 the first culminating body is 14% of the swarm (`tab_cycle.tex`). Report the share of slugs (or of robots in slugs) that reach the light *per body* alongside the pooled criterion. Likewise, not every amoeba aggregates: a minority stay behind as non-aggregating "loners" (from memory, discussed as bet-hedging in the 2010s). A third of the robots is more than I would expect, but a non-zero remainder is not unbiological.
6. **[minor] Wording.** "Phototaxis away from food" (`slugbot.tex:206`) is still muddled: slugs move toward light, and leaving the feeding zone follows from that. The real cue is "migrate toward light and heat until conditions favour culmination". The hunger threshold (25 s) is only about 4 relay periods, while competence in the organism takes hours of starvation, many periods. That is fine for simulation time, but say so in the parameter appendix.
7. **[minor] Stalk robots revive.** In the organism, stalk cells vacuolate, build cellulose walls and die. Here they revive on food like spores (`:211–212`). This is fine for robots, which should not be thrown away, but name it in Table 3 ("stalk dies: no, revives on food").

### Requests for the next version
1. Add the refractory sweep (0, 1, 4 s) to `cycle_outcomes` as a paired arm, and cite it at `slugbot.tex:168` (W1).
2. Run one sweep with feeding switched on (`food0 > 0`) and a food-beacon or timer trigger in place of starvation, so starvation and germination appear in at least one number (W1).
3. Add Table 3 rows for slug coordination, frequency competition ("no") and stalk death ("no") (W3, W4, W7).
4. Report the realized stalk fraction per body, with its spread across seeds, and a per-body arrival metric (W2, W5).
5. If fates move into the mound, test whether front-sorted prestalk robots that keep clicking improve recruitment (Borrow #1).

### Questions for the authors
1. With `refr = 0`, do waves become disorganized (re-excitation, ringing) or do robots simply lose their bearing? A wave-count or bearing-error trace would show which mechanism fails.
2. How many robots end up as stalk at N = 50 and N = 80, and does any later behaviour use the stalk?
3. Among the robots that never join, how many last heard a pulse before the pacemaker turned slug, and how many never heard one (out of earshot)?

### What *Dictyostelium* actually does
| Real mechanism | What the work does | Accurate? | Missing |
| --- | --- | --- | --- |
| Starvation (hours) makes cells competent | Hunger threshold (25 s) → competent (`:216`) | Yes (time scale compressed) | Never tested; all runs start starved |
| Fed early cells return to growth | Food during stage 1 → feed (`:220`) | Yes | — |
| Collective firing switches on with density (Gregor 2010) | Any lone competent robot fires after 12–36 s | No | Density-gated firing (Borrow #2) |
| cAMP relay with delay and refractory period | 0.3 s delay, 4 s refractory | Yes | Refractory never ablated in repo (my probe: −20 to −25 pts) |
| Adaptation: ignore the back of the wave | Bearing only from the accepted pulse | Yes | — |
| Faster centres capture territory; period shortens | Fixed 6 s period, first wins | No (table: "partly") | Frequency competition |
| Stepwise movement with each wave | Move 4 s, then listen | Yes in pattern, different cause | — |
| Many territories, many fruiting bodies | Several slugs | Yes | A metric that treats it as normal |
| Fates set in mound; prestalk sorts to tip | Role chosen after culmination by map position | No | Early fate, sorting |
| Tip signals through mound and slug | Signalling stops at slug onset (`:144`) | No, named | — |
| Slug led by tip, coordinated by waves | Each robot steers on own light and map | No, not named | Table row |
| Slug narrow at tip; most cells crawl | Wide head; interior brakes | No, named | — |
| Phototaxis, thermotaxis; slug as a lens | Each robot reads lamp on its own | Partly | Body-level gradient sensing (Borrow #1) |
| Overhead light/drying → culminate, can skip migration | 20% of map lit → culminate; mound in light culminates at once | Yes | Claim it |
| Stalk ~20%, regulated; stalk cells die | Front 20% of own map; revive on food | Partly | Regulation, report the fraction |
| Spores germinate on food | Dormant until food sensed (`:211`) | Yes (fixed) | Never exercised in a run |

### Borrow these next
Ranked by how much I expect each to help the paper's own open problems (a task where the collective wins, recruitment, fragmentation).

1. **The slug as a body-level gradient sensor.** The slug does not phototax by each cell reading the lamp. From memory, the slug acts as a cylindrical lens that focuses light on its far side, and slugs follow thermal gradients far shallower than one cell could resolve. The robots already gossip an at-site flag (`:203`). Have them gossip their quantized intensity (8 levels, Table 1) instead, and let each robot fit a gradient across its own map. A 50-robot body spans about 15 r. A shallow or noisy gradient that one robot's 8-level sensor cannot resolve could then be climbed by the body but not by a lone robot. That is the "task where the collective wins" the paper says it lacks (`slugbot.tex:365`, open question 6), it uses the maps, and it is the organism's own trick. Test it as lamp gradient steepness vs. success, slug vs. single robot.
2. **Density-gated, frequency-competing centres.** Let a robot fire spontaneously only after it has heard or touched k other starving robots recently (Gregor's dynamic quorum, already cited). Let a pacemaker's period shorten as its own map grows. Small, isolated centres then stay silent, and the larger centre out-paces and absorbs its neighbours. Prediction: fewer, larger slugs at N = 80 (currently 3.9 slugs, first body 14%).
3. **Fates set in the mound, prestalk at the front, tip keeps clicking.** Choose roles at slug onset, biased by internal state (battery is the obvious analogue of the nutritional and cell-cycle bias on fate, from memory). Prestalk robots move to the front, keep clicking during migration so stragglers still hear the body, and stay as the stalk. My crude probe last round (old pacemaker keeps clicking wherever it is) did not help. The tip must be at the front for this to work.
4. **Ratio regulation by gossip.** If the prestalk share in a robot's map falls below 20%, the frontmost prespore robots convert, as each half of a cut slug restores its proportions.
5. **Interior crawling.** Braked robots push weakly toward the head, as cells throughout the slug contribute motive force (from memory).

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Order and triggers are right, germination is now food-gated and Table 3 is mostly honest; fate timing and slug coordination are still wrong, and one is unnamed. |
| N2 | Biology used for function | 5 | Only the relay (and the listening pauses) are tested; starvation, feeding, germination and the stalk appear in no number, and the refractory ablation exists only in my probe. |

---

## 6. The Postdoc (Meta-reviewer)

*Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal.*

**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

### The short version

This round the reviewers split more widely than last time: one Reject (Reviewer 2), three Major (Advisor, Builder, Naturalist) and one Minor (Champion). The split is less deep than it looks. All five accept the central comparative result: maps beat touch-only steering, 29/40 against 1/40, with 28 vs 0 discordant pairs. I recomputed this from `cycle_outcomes.json` and got the same answer: McNemar p = 7.45e-09, paired culminated share −33.8 points (t-CI −40.4 to −27.2). The engineering also holds up again:
- `node experiments/test_contract.mjs` prints "all contract checks passed", including the negative control (47 s, on a writable copy).
- `test_determinism.mjs` passes 3/3.
- `python3 experiments/plot.py` on a copy regenerates `paper/generated/` byte for byte (`diff -rq` is empty).
- After `node experiments/record.mjs`, `plot.py teaser waves snap` reproduces the three recorded figures byte for byte.

I re-checked every probe the reviewers ran: the summary statistics from their committed scratch rows, plus one fresh rerun of each probe. All of them hold. Two of them change what the paper can claim:

1. **The benchmark does not need the collective.** Reviewer 2's lone-phototaxis arm (relay off; starving robots drive at the lamp) culminates 87.2% of a 50-robot swarm, against 60.4% on own maps, over the same 10 seeds. The paired difference is +26.8 points (t-CI +16.4 to +37.2), and the median first culmination comes at 63 s against 143 s. I reran seed 11 and got the row exactly (culminated 0.80, front 6.86 r).
2. **The headline runs at a rate the paper calls unbuildable, and the 0.54 exponent depends on how h is measured.**
   - At 1 Hz the N = 50 cycle drops from 8/10 to 5/10 successes (3–0 discordant; −11.8 points, CI −23.4 to −0.2).
   - If h is taken at the top rate instead of averaged over broken-up bodies, the h exponent moves from 0.54 to 0.61.

None of this touches maps-vs-touch. It does mean rewording the abstract's memory, √h and "tolerates" sentences, and finding a task the collective must win.

### Where the reviewers agree

- **Maps vs touch-only is real and paired** (Advisor Strengths, Champion S1, R2 Summary).
- **The memory mechanism is a hypothesis, not a finding** (Advisor W1, R2 W5, Champion Request 4).
- **The scaling contribution is overstated.** "Tested on held-out body shapes" (`slugbot.tex:69`) contradicts Sec. 6.4, and h is confounded with N (Advisor W4, R2 W9).
- **"Tolerates" is a failed rejection, not an equivalence** (Advisor W5, R2 W8; same 9/20 vs 12/20 example).
- **The 5 Hz default is unbuildable, and the buildable budget was never run in a life cycle** (R2 W3, Builder W2; both probed it).
- **Success mostly means recruitment plus several small bodies** (Champion W1, R2 W7, Naturalist W5).
- **DESIGN.md and the site disagree with the paper** (Advisor W6; Builder W3 and R2 Q5 on DESIGN.md:150 vs :152, :169).
- **The lamp is still easy** (R2 W4, Builder W6).

### Where they disagree, and who's right

1. **Reject, Major or Minor?** Major. R2's phototaxis probe is correct and serious for ANTS/DARS: a non-collective controller beats the showcase on its own endpoint. But the paper's *claims* are comparative, and it already admits "a lone robot gets there faster" (`slugbot.tex:365`). The probe forces an experiment and a reframing; it refutes no stated result. The Champion's Minor ("mostly about how results are stated") does not survive the phototaxis and 1 Hz numbers.

2. **Is `nomap` a clean one-variable control (Champion S1) or a mislabelled strawman (R2 W6)?** Both are right about different things. The code changes only `C` and `cnt` (`v4-relay-cycle.html:255`), so it is a one-variable *steering* ablation. Slug onset, the culmination trigger (`m.esh`, `:260`) and give-up (`:250`) still read the map, so "no map" in Table 5 and the README is mislabelled. Call it "touch-only steering". R2's point about untuned Eq. 1 constants is fair but secondary. I confirmed that the single `nomap` success (N = 35, seed 44) is a degenerate run: every map-steered arm succeeds on it, the first culminating body is 2 robots, and `maxSlugs` = 0.

3. **What explains the oracle results?**
   - Reviewer 2 hypothesised that `oraclepos` loses because departed members drag the COM. The Champion's `posc` probe removes exactly those members from the COM, keeping the count. I checked the patch in `/tmp/scratch1-champion/repo` and reran N = 35, seed 55 exactly. It is far worse: 2/20 against 17/20 on own maps, −26.0 points (t-CI ±7.7; the Champion's ±7.2 is a z-interval), retention 0.45 against 0.91. **The Champion is right that this refutes R2's hypothesis in its simple form.**
   - The Champion overreaches in saying it "turns a hypothesis into a mechanism". It is one scratch variant, and the Advisor's freshness confound (map at `maphz` 4 Hz vs oracle every step) is untested.
   - The Advisor's `ttl` = 1.5 s probe gives 6/8 against 8/8 and culminated 0.55 against 0.65, with retention 0.92. It is consistent with `posc`: briefly lost members must stay in the COM, and 1.5 s still bridges most gaps. The probes agree. The paper still needs the matched experiments.

4. **"Built only from contact": false (R2 W2, critical) or acceptable?** R2 overstates it. The abstract says "Robots also hear click pulses, see a lamp and read a compass" (`slugbot.tex:52`), so the compass is not hidden. The substance is right, though. Every edge bearing uses the shared compass frame, and no life-cycle arm stresses it. The Builder's run at 15° bias (N = 20) gives 7/10 against 6/10. That is encouraging, but it is one N and 10 seeds. Fix the wording ("contact graph in a shared compass frame") and add the arm. This is major, not critical.

5. **1 Hz: does the cycle survive?** R2 (N = 50, `ttl` 4) finds 8→5/10, −11.8 points. The Builder (N = 20, `ttl` 8) finds 6→5/10, −3.0 ± 17.8. Both are correct, and I recomputed both from their rows. They differ in N and in lifetime, and the lifetime is what the 1/T law says should compensate. Neither tested the budget as proposed: broadcast, changed entries only, 1–2 Hz, 8 s, at N = 50. That is the experiment.

6. **Light range: no-op (R2) or binding (Builder)?** Both are correct. At N = 20, unlimited range has 0 vs 0 discordant pairs over 20 seeds. At N = 50 it gives 18/20 against 13/20 (1 vs 6 discordant; culminated +6 ± 5). I confirmed R2's geometry: the farthest point of the N = 20 arena is 50.5 r from the lamp, inside the 60 r range.

7. **Multiple slugs: overclaim (Champion) or normal biology (Naturalist)?** Both are right. The fix is the same: report per-body arrival and first-body share next to the pooled criterion.

### Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes with negative control | A, C | Confirmed | Ran on a writable copy: "all contract checks passed", 47 s. Determinism 3/3 PASS. |
| `plot.py` regenerates `paper/generated/` byte for byte | C | Confirmed | `diff -rq` empty. Teaser, waves and snapshot figures are also byte-identical after `record.mjs`. |
| Maps vs touch 29 vs 1, 28–0, p = 7.5e-9, Δ −33.8 | A, C, R2 | Confirmed | Python on `cycle_outcomes.json`. |
| Oraclepos 21/40, 12 vs 4, p = 0.077, Δ −5.0 (−9.1 to −0.9) | A, C | Confirmed | t-CI −9.2 to −0.7 (t vs z). |
| Lone phototaxis 7/10, culminated 87.2% vs 60.4%, +26.8 (16–37), first culmination 63 vs 143 s, 8/10 at 7 r | R2 | Confirmed | Recomputed from `probe_rows.jsonl`. Patch read (`:240`, one line). Seed 11 rerun matches exactly. |
| 1 Hz: 5/10 vs 8/10, 3–0, −11.8 (−23.5 to −0.1) | R2 | Confirmed | Recomputed. Seed 66 rerun matches exactly. |
| `failNoArrOnlyOwn` = 0, so "arrival never fails on its own" | R2 | **Stale** | That macro is not written by current code. Deleting `numbers.tex` and rerunning `plot.py` drops it. From current rows: 1 own-map run fails only on arrival. The point survives in weakened form. |
| N = 20 arena entirely within 60 r; nolightlimit 0 discordant at N = 20 | R2 | Confirmed | 50.5 r by arithmetic; 0 vs 0 from `cycle_robust.json`. |
| `nomap` success is a degenerate run, same in all map arms | R2 | Confirmed | N = 35, seed 44: success in default, nomap, oracle, oracleslug, oraclepos; body 2, `maxSlugs` 0. |
| `ttl` = 1.5: 6/8 vs 8/8, culminated 0.55 vs 0.65, retention ≈ 0.92 | A | Confirmed | `probe_ttl15.txt` against the committed rows (all 8 succeed). |
| h averaged over all rates; exponent 0.61 when h is taken at 4 Hz; N = 50, T = 2, h 4.1 vs 8.0 | A | Confirmed | `jobs.mjs:118-124`. My refit: 0.542 (all rates) vs 0.612 (top rate); h at 0.25 Hz 4.06 vs 7.99 at 4 Hz. |
| Site still carries v2 claims (`index.html:128,132,133`) | A | Confirmed | Read the lines ("55% … 70%, within the noise", "hop-count law", "as fast as with an oracle"). |
| `\scaleRtwo`, `\scaleSlope` stale; `write_numbers` merges old macros | A | Confirmed | `plot.py:572-582`. A clean run drops 31 macros. Only `\waveT` is used in the tex, and `record.mjs` regenerates it. |
| First-body median ≈ 0.23; five under 0.10; 6/40 first body ≥ 50%; 18–0 at ≥ 20%, 10–0 at ≥ 33% | C | Confirmed (median 0.257) | Five ≤ 0.10 counts one run at exactly 0.10. |
| Fresh SEEDS20 own maps 6/10 and 5/10; pooled 40/60 | C | Confirmed | The 20 overlapping rows are identical; the 20 fresh ones give 11 successes. |
| `posc` 2/20, −26.0, retention 0.45 | C | Confirmed | Recomputed from `posc.jsonl`. Seed 55 rerun matches exactly. |
| Stress runs at N = 20: ref 6, radio 1 Hz/8 s 5, light 30 r/30° 6, compass 15° 7, pairing 15% 5; Δ −3.0 ± 17.8, −7.5 ± 20.2, −9.0 ± 14.5 | B | Confirmed | `out_20.json`. The ref rows equal the committed rows exactly. CIs are z-based. |
| Refractory 0 s: N = 35 5/10, −20 pts (9/10 worse); N = 50 2/10, −25 (8/10 worse); 1 s mild | N | Confirmed | Recomputed from `out_*.txt`. N = 50, seed 11, `refr` 0 rerun matches exactly. "First slug" times are means (224, 194 s); medians are 180 and 185 s. |
| Fates chosen at stage 4 from map position | N | Confirmed | `v4-relay-cycle.html:145-150`. |

### Does the response hold up

- **M1** partly: paper, README and AGENTS.md are clean, but `site/index.html:128,132,133` still carries v2 claims (RESPONSE says the site was cleaned), and new overstatements appeared at `slugbot.tex:52,69,380`.
- **M2** holds (Table 2: body share 0.45 vs 0.96, speed 0.400 vs 0.216 at N = 50); the arm is mislabelled "no map".
- **M3** holds numerically; the oracle also differs in freshness (Advisor W2).
- **M4** reproduces (held-out 5%/9%), but the h definition shifts the exponent by 0.07 and knees have no CIs.
- **M5, M7, S5, contract (`BRAIN_P`)** hold. **M6** partly (`refs.bib:278-323`; Dicty-robotics, taxis, consensus centroid missing).
- **S1** partly (range no-op at N = 20, no occlusion); **S2** partly; **S3** germination holds, ablations not run; **S4** partly (DESIGN.md:152 contradicts :150); **S6** not done.

### What to ignore (for now)

- **A full 802.11 collision model**; a simple broadcast mode is enough. **30 seeds per robustness row** (R2 Req 7); equivalence margins at 20 seeds fix the wording.
- **Hormone-inspired robots** (R2 W10) and the **museum, kit and PCB routes** (Builder): later.
- **Naturalist Borrows 2–5** (frequency competition, early fates, ratio regulation, interior crawling). Keep them as open questions. Borrow 1, body-level gradient sensing, is the exception: it is the most promising way to answer M1 below.
- **The Table 2 L/W outlier at N = 20** (Advisor W9). Use a median and move on.
- **The video and GIFs from v2.** The site already says so.

### The revision plan

#### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | Commit R2's `photo` arm as a `cycle_outcomes` condition (all 4 N, paired). Then add one task variant where a lone robot fails, chosen before running it. Options: a lamp too dim or too shallow for one 8-level sensor (Naturalist Borrow 1: gossip intensity, fit the gradient across the map), occlusion by robots, or lamp range fixed at about 0.5× the arena length at every N. Report own maps against phototaxis and touch-only on it | M–L | R2 W1, W4; C W5; N Borrow 1 | A table where own maps beat lone phototaxis on culminated share with a paired CI, or the abstract says plainly that this benchmark does not need the collective |
| M2 | Add a broadcast radio mode (one frame per robot per period, changed entries only, heard by all contacts). Run 1 Hz / 8 s at N = 20 and 50, 20 seeds, as Table 7 rows. Make it the default if it holds within a stated margin | M | R2 W3; B W2 | Headline numbers either come from a budget DESIGN.md says a radio can carry, or the abstract says they need 5 Hz unicast |
| M3 | Rewrite the abstract, conclusion and contributions. Use culminated share as the primary endpoint (59% vs 25%). Change "three runs in four" to the pooled 40/60. Report first-body share and slugs per run. Write "one candidate explanation" for memory, "sublinear, exponent 0.54–0.61, confounded with N" for scaling, and "no loss larger than X points" for tolerance. Rename "no map" to "touch-only steering". Describe the maps as "contact graph in a shared compass frame". Drop "held-out body shapes". Generate the site captions from `numbers.tex` | S | A W1, W3–W6; R2 W2, W6, W8, W9; C W1, W2 | `grep -n "three runs in four\|held-out body\|memory carries\|tolerates" paper/slugbot.tex` is empty, and `site/index.html` contains no hand-typed result |
| M4 | Mechanism ablations, paired, 10 seeds × 4 N: a `ttl` sweep (1, 2, 4, 8 s); oraclepos held at 4 Hz; the Champion's `posc`; a touching-component oracle with a T-second membership window; a membership oracle with a matched give-up timeout | M | A W1, W2; R2 W5; C Req 4 | The memory sentence cites a single-variable result, or stays labelled as a hypothesis |
| M5 | Commit the refractory ablation (0, 1, 4 s) and one food-on run (`food0 > 0`) to `cycle_outcomes`, and cite it at `slugbot.tex:168` | S–M | N W1; N2 | Table 4 or 5 has at least two biology ablation rows besides the relay |
| M6 | Related work: emergent taxis of connected swarms, swarm-bot coordinated phototaxis, consensus-based centroid estimation, *Dictyostelium*-inspired robot aggregation. Find each through a library or index search, not from memory. State the delta against each, especially against the phototaxis neighbours, given M1 | S–M | R2 W10; A red pen | Each is cited with a checked DOI, and "What is new" names the delta |
| M7 | Hygiene that keeps every number true. On a full run, `write_numbers` must not carry over stale macros (purge `\scaleRtwo`, `\scaleSlope`, `\fail*`, `\jumps*`, `\mig*`). `knee()` must log dropped cells. Measure h on the intact body (top rate) and add seed-bootstrap CIs on the exponents. Fix DESIGN.md lines 1, 152 and 169 | S | A W4, red pen; B W3; my check | Deleting `numbers.tex`, then running `record.mjs` and `plot.py`, reproduces the committed file exactly |

#### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | Life-cycle compass arms (15° and 30° bias, plus spatially correlated disturbance). Put the Builder's four stress rows at N = 50, 20 seeds, into Table 7 | M | R2 W2; B Req 3 | Table 7 has compass rows at both N |
| S2 | Neighbour-motor deafness: deaf if any touching robot drives faster than 0.3 r/s | S | B W4; R2 W11 | One Table 7 row |
| S3 | Restructure: maps vs touch vs oracles directly after Sec. 6.1; v1-era material to an appendix; drop "not a result" and the iteration footer for the ANTS version | M | C W3, W6 | The first results section is the paired control |
| S4 | Equivalence margins (TOST) for "tolerates" rows; note Holm on the six comparisons; a stratified (CMH) check by N | S | A W5, W7, W10; R2 W8 | Every "tolerates" has a stated margin |
| S5 | One bench sheet: Velostat force curve, braked-mecanum push test, click detection with own and neighbours' motors running | M | B W1, Req 1 | Any measured number in DESIGN.md |
| S6 | Floor area per N in metres; reconcile the camera arena | S | B W5 | The build plan names a room |
| S7 | Table 3 rows: slug coordination "no", frequency competition "no", stalk death "no (revives)"; report realized stalk fraction | S | N W2–W4, W7 | Table matches code |

#### Nice

- N1: Register an N = 200 knee prediction, using h measured on the intact body, before running it. Effort S–M.
- N2: Per-body arrival metric (share of bodies that reach the lamp). Effort S.
- N3: COM jump magnitudes (C Q3) and a wave trace at `refr` = 0 (N Q1). Effort S.
- N4: Promote the three-level hearing result to a figure (A red pen). Effort S.

### Reframing the story

**One-sentence claim.** *"A body map gossiped only along the contact graph, in a shared compass frame, lets a robot swarm keep together through a slime-mold life cycle: steering on it raises the culminated share from 25% to 59% over touch-only steering, exact positions do not improve it, and what it supplies is membership that survives brief losses of contact. We measure what it costs in message rate and pairing error, and we test it against a lone-robot baseline on a task where one robot's sensor is not enough."*

**Framing that survives Reviewer 2.**
- Lead with the paired control and the "memory, not geometry" contrast, labelled as hypothesis until M4 lands.
- Say up front that on the open-lamp benchmark a lone phototaxing robot does better. Then show the task where the body wins (M1). If no such task is found, the paper is an honest perspective about a primitive, not a demonstration that the life cycle is useful.
- Name the compass and the radio as part of the design, and run the headline at a buildable radio budget.
- Report the refractory ablation alongside the relay ablation. Two borrowed mechanisms that bite is a better biology story than one.

**Distance to each venue.**
- *Frontiers perspective.* Close once M3, M6 and M7 are done. Those are text and hygiene changes, a few days' work.
- *ANTS/DARS.* Far until M1 and M2 come back. R1 cannot reach 7 while a non-collective baseline wins the benchmark.

### Note to the author

Every reviewer probe reproduced to the row, which is your doing. The flip side is that the repo now tells you unambiguous things, and two of them are uncomfortable. On this benchmark, a robot that just drives at the lamp does better than the slug. And the cycle has only been shown at a radio rate you yourself say cannot be built.

Don't argue with either. Commit the phototaxis arm as a control, and design the task the body has to win. The Naturalist handed you the obvious candidate: a gradient too shallow for one sensor, read across the map. Run the broadcast budget. If both go your way, you have an ANTS paper. If they don't, you have an honest perspective with the best reproducibility I've reviewed.

Do the cheap things this week (abstract, site, stale macros, DESIGN.md:152), and commit the Naturalist's and Champion's probes under your own scripts.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| P1 | Verified soundness | 6 | No code bug moves maps-vs-touch, but verified contradictions move headline sentences: the h exponent shifts 0.54→0.61 with its definition, "three in four" is 40/60 on all seeds, "held-out shapes" is false, the site contradicts the paper, and stale macros persist. |
| P2 | Reproducibility and hand-off | 7 | Contract and determinism tests pass, and plot.py plus record.mjs regenerate tables, numbers and figures byte for byte; but write_numbers keeps stale macros, clean regeneration silently needs record.mjs, the site is hand-typed and SCORES.md (cited by AGENTS.md) is absent. |

### Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | 6 | Confirmed: site contradictions, untested memory claim in abstract, "held-out body shapes", h-definition shift. |
| A2 | Statistical and experimental rigor | 7 | 7 | Paired tests and failing controls verified; knife edge, freshness confound and 5-seed knees confirmed as stated. |
| R1 | Robustness to hostile probing | 4 | 4 | Phototaxis (+26.8 pts) and 1 Hz (8→5/10) probes both reproduced; the stale-macro and compass overstatements are not enough to lift it. |
| R2 | Novelty and positioning | 5 | 5 | Five neighbours added (refs.bib:278-323); taxis, swarm-bot phototaxis, consensus centroid and Dicty-robotics still missing. |
| C1 | Significance of the contribution | 7 | 6 | The verified phototaxis arm beats the showcase life cycle on its own endpoint, and the first body is a median 26% of N; the claim "steer a swarm" is not yet strong and true. |
| C2 | Clarity and narrative | 7 | 7 | Structure complaints confirmed; prose and generated tables are clear. |
| B1 | Hardware realism of the model | 6 | 6 | Stress runs reproduced; 5 Hz unicast default and own-motor-only deafness confirmed. |
| B2 | Path to a physical build | 5 | 5 | DESIGN.md:150/152/169 contradictions confirmed; no bench data. |
| N1 | Mechanistic fidelity | 7 | 7 | Food-gated germination and stage-4 fate assignment confirmed in code. |
| N2 | Biology used for function | 5 | 5 | The refractory probe reproduces (−20 to −25 pts) but lives only in scratch; the repo still ablates only the relay. |
| P1 | Verified soundness | 6 | 6 | See Rubric scores. |
| P2 | Reproducibility and hand-off | 7 | 7 | See Rubric scores. |
