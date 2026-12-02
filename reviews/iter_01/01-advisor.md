# The Advisor — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

## Summary

v3 rebuilds the life-cycle evaluation to answer last round's review. There is now a touch-only arm, a single-variable "exact positions" oracle, two membership oracles, paired statistics (McNemar on success, paired CI and sign test on culminated share), a 3×3 threshold sweep, and a hardware-robustness table at 20 seeds. The scaling law was refitted with free exponents and checked on held-out loss levels. The headline is that maps succeed in 29/40 runs, touch-only steering in 1/40 and the exact-position oracle in 21/40, so what matters is membership with memory, not geometry.

What I checked:
- `node experiments/test_contract.mjs` passes all checks (73 s).
- Three committed `cycle_outcomes` rows reproduce exactly: default and oraclepos at N=20, seed 11, and nomap at N=50, seed 22.
- The 20 overlapping default rows in `cycle_robust.json` and `cycle_outcomes.json` agree.
- I recomputed the McNemar p-values (12 vs 4 → 0.077; 28 vs 0 → 7.5e-9). Both are correct.
- I re-analysed the committed rows and ran one small exploratory probe (below).

The central comparison of maps against touch only is now as solid as anything I see at DARS. The secondary claims need more work. Those are the mechanism ("memory"), the oracle result, the √h exponent and the robustness "tolerates" statements. In several places the abstract states them more firmly than the experiments do.

## Strengths

Keep all of these.

- **A control that fails, and a large paired effect.** Touch only gives 1/40 against 29/40, with 28 discordant pairs to 0. The culminated share falls 33.8 points (CI −40.2 to −27.4). This is the paper's best result, and it is rigorous.
- **The oracle is now a one-thing swap of COM geometry** (`v4-relay-cycle.html:254,400`). It uses the same culmination trigger (`:260`), and the `!obs.oracle` exemption is gone. Reporting that the oracle is *worse*, with "we do not have a confirmed explanation", is exactly the candour I asked for.
- **The slug metric can now fail, and it does.** Degraded maps leave 45% of the swarm in the largest body. The warning that speed alone would have scored broken maps as better (Sec. 6.2) is a good methods lesson. Keep it.
- **The per-N trend sentence is gone**, and the reason is given (Sec. 7, last paragraph of the outcomes section).
- **The pairing-error budget is now set from life-cycle outcomes** (Table 7), not from map error. That is what I asked for.
- **The hearing ablation is a good experiment.** Hear-all / deaf+pause / deaf-no-pause gives 17 / 12 / 1 at N=20. It is a three-level dose with a clean story, and it turns a hardware worry into a requirement.
- **Every number is still a macro.** I found no hand-typed result in `slugbot.tex`.

## Weaknesses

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

## Requests for the next version

1. A memory ablation (`ttl` sweep or held-membership oracle), paired, at 10 seeds × 4 N.
2. An oracle arm held at 4 Hz, to separate freshness from accuracy.
3. Culminated share as the primary endpoint in the abstract and conclusion, plus a sentence on why the 5 r front criterion is near-automatic.
4. Re-measure h on intact bodies and report bootstrap CIs on both exponents. Fix "hop diameter".
5. Equivalence margins for every "tolerates" claim.
6. Regenerate the site from `numbers.tex`.

## Questions for the authors

1. Were the slug-rule parameters (`front`, `settle`, `push`, `lag`) tuned on own maps? If so, the oracle's deficit may be a tuning artifact. Have you retuned under the oracle?
2. Which of the touching-component oracle's differences (stage-agnostic membership, C = 0 when alone, no memory) explains the drop to 39% kept?
3. Using an h measured on the intact body, what knee do you predict for N=200 at T=4? Will you register that prediction before running it?

## Red pen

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

## What would make me proud

- One headline sentence that survives every reviewer: "Contact-gossiped maps raise the culminated share from 25% to 59% (paired Δ 34 points, CI 27–40) over touch-only steering, and an exact-geometry oracle does not improve on them." Then a separate, *tested* sentence on why.
- A mechanism section built from two single-variable ablations, memory (`ttl`) and freshness (held oracle), that predicts the oracle result instead of explaining it afterwards.
- An h exponent measured on an intact body, with a CI and a pre-registered N=200 prediction that the run confirms or refutes.
- A site, README and paper that cannot disagree, because all three read the same `numbers.tex`.

You took last round's criticism seriously and answered it with experiments rather than adjectives. That is the habit I most want to see. The remaining gap is narrow: stop the abstract from explaining what the experiments have only measured.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | Core maps-vs-touch claim is fully supported, but the abstract states an untested memory mechanism, misnames and overstates the √h result, and the site still carries contradictory v2 numbers. |
| A2 | Statistical and experimental rigor | 7 | Paired designs, McNemar, CIs, threshold sweep and failing controls are now in place; remaining gaps are the knife-edge success metric, a non-pure oracle (freshness), h measured across broken bodies and no equivalence margins. |
