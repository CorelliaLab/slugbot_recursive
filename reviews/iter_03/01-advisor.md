# The Advisor — Review of "Slugbot: Body Maps Gossiped Along Contacts Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

## Summary

The manuscript asks what a private, contact-gossiped body map contributes when a robot swarm runs a *Dictyostelium*-style cycle: feed, relay, stream, slug, culminate, disperse. The headline is 59% of the swarm culminating on own maps against 25% with touch-only steering (40 paired runs). Since the last round the authors have done four things. They reran four arms on held-out seeds 121–220, and the "maps beat the oracle" gap vanished. They added an `oraclelp` arm, which shows that smoothing recovers about as much as remembered membership. They added two dim-lamp controls and a steepness axis. They ran broadcast at every N, plus an "everything at once" stress test. A lone robot still beats the collective on both lamps, and the paper says so plainly.

I checked the following. `node experiments/test_contract.mjs` passes. `python3 experiments/plot.py` run on a copy regenerates `paper/generated/` byte-identically, except for three recording-dependent figures it skipped. I re-ran 6 life cycles (N = 50, seeds 11/22/33, `bcast` and `default`), and they reproduce the committed rows exactly. I also recomputed several pooled and split statistics from the committed JSON.

This round has real science in it. The held-out-seed experiment overturned one of your own claims, and you printed that. Where the work still falls short is at the seams. Three fixes promised in RESPONSE.md did not reach the text. The headline number comes from the seeds you tuned on. The mechanism table has not been replicated on the seeds that just showed you how large seed artifacts are.

## Strengths

1. **The held-out-seed experiment is exemplary.** It was declared in `PREREG_iter03.md` before it ran. It confirmed the large effect (touch-only −32.7 vs −33.8 points) and dissolved the small one (oracle −0.7 vs −5.0), and the paper reports both (`slugbot.tex:307`, `:315`). Keep this exactly as it is.
2. **You retracted a claim when your own data turned against it.** The membership story became "a center that does not jump" (`:315`), with $-2.8 \pm 5.6$ reported as "not shown" in Table `tab:prereg`. Students rarely do this unprompted.
3. **The pre-registration scorecard** (`:373–397`) lists failed and "mostly failed" verdicts next to the ones that held. This is the right standard.
4. **The honest negative baseline is still in place.** The abstract still says "neither benchmark needs the collective yet". The steepness axis was pre-registered so that it could have rescued the collective, and it did not.
5. **Everything regenerates.** Macros come from JSON, `plot.py` now asserts seed counts (`plot.py:508`, `:702`), and the sims are deterministic (verified above).

## Weaknesses

1. **[major] Three fixes promised in RESPONSE.md are not in the text.**
   - M1(e) says "built only from contact" was removed. The abstract still says the map is "built by each robot from physical contact alone" (`:52`), but the bearings come from a compass.
   - M1(h) says "the body senses collectively" was replaced. Contribution 3 still says the body "does sense the gradient collectively" (`:69`; PDF line 82).
   - M1(g) says "hardware-honest" became "hardware-motivated". It is still "hardware-honest" at `:100`.
   - M1(f) claims `:159` was reconciled. It still says counting briefly out-of-contact robots "is what keeps a slug together". That is the membership claim `:315` now disowns.
   - `\iterNo` is still `02` (`:29`), so the PDF footer and Appendix C both say "iteration 02".

   *Standard:* a response letter is a contract. Before you write "Done", grep the PDF for every phrase you claim to have removed.
2. **[major] The headline number comes from the tuning seeds.** By your own disclosure (`:307`), the constants were hand-set while watching seeds 11–110. On held-out seeds, own maps culminate 51%, not 59%.
   - I split the committed data by seed set. Own maps are lower on the held-out seeds at every N (56→46, 64→56, 60→54, 55→46). Unpaired, the drop is 8.0 points (z ≈ 2.7).
   - The abstract, contribution 2, README and site all lead with 59%.

   *Standard:* lead with the held-out estimate (51% vs 18%), or with the pooled 80-run estimate. I computed the pooled paired contrasts: own vs touch-only −33.3 (CI −37.5 to −29.0), own vs exact positions −2.9 (−5.9 to +0.2), and own vs remembered body −1.4 (−4.6 to +1.7). Report 59% only as the tuning-seed figure.
3. **[major] The mechanism table has not been replicated on held-out seeds.**
   - Moving to held-out seeds changed two paired contrasts by 4.3 and 8.8 points: `oraclepos` went from −5.0 to −0.7 and `oraclewin` from −5.8 to +3.0.
   - Every remaining claim in Table `tab:mech` is of that size and rests only on the original seeds: lifetimes of 1 and 8 s "each cost 6–8 points", "4 s best", `oracleposf` −6.5, and `oraclelp` −8.6 (`:315`).
   - That 4 s is best on the seeds where 4 s was chosen is what tuning would produce.

   *Standard:* rerun `cycle_mech` on seeds 121–220 before claiming any effect under about 10 points. Until then, say these effects are unreplicated.
4. **[major] The dim-lamp controls confound pooling with heading agreement.**
   - In `dimind` every slug robot draws its own random heading on each tumble (`sims/v4-relay-cycle.html:265–266`).
   - In `dimperm` each robot shuffles levels independently on every map rebuild (`:168`).
   - In `dimnofit` each robot gets its own random heading at slug onset (`:144`).

   All three controls destroy *consensus* as well as *information*, so a slug that disagrees with itself will fail whatever the sensing. `dimperm` (12%) falls *below* the random-heading arm (20%), which suggests the controls fail through incoherence. The conclusion that "the fit across the map ... is what moves the slug" (`:359`) does not follow. *Standard:* add a control that keeps agreement and removes information. Two options:
   - Fit the plane to a shared, uninformative field, for example levels replaced by a fixed random linear function common to all robots in a run.
   - Run a slug-level run-and-tumble on the map-averaged level, with tumble directions shared through the rumor channel.

   Pre-register it.
5. **[major] A per-N trend is read from noise in the abstract.** "Drops by 4 to 9 points depending on swarm size" (`:52`, PDF line 31) implies an N effect. A one-way test of the 80 paired broadcast differences across N gives F = 0.27, so there is no heterogeneity. The pooled effect is −6.4 points (95% CI −10.3 to −2.5). Your own text says ten seeds per size cannot carry an N trend (`:319`). *Standard:* report the pooled effect and CI in the abstract. Put the per-N values in Table `tab:radio` only.
6. **[major] The airtime figure is still a whole-run average.** S6 is marked "partly done". I ran 3 `bcast` seeds at N = 50 with the new `bytesSlug` metric. Slug-phase airtime is 81, 101 and 85 bytes/s per robot, against 11–17 bytes/s averaged over the run. That is about 7× the "about 11 bytes per second" in the conclusion (`:467`). The radio is still buildable at those rates. The number is wrong, though, and a reviewer at DARS will find it. *Standard:* rerun the broadcast rows with `bytesSlug` and quote slug-phase airtime and its peak.
7. **[minor] Contribution 4 attaches the wrong exponent to "body size".** The 0.5–0.6 exponent is the one for $h$. Against $N$ it is 0.33 (`\scaleExpN`). Also, $R^2 = 1.00$ on 12 points with 3 parameters says little. Report residuals instead.
8. **[minor] The conclusion says "without them" when only steering lost the maps.** It says a quarter of the swarm culminates "without them" (`:467`). The touch-only arm still uses maps for slug onset and culmination (`:309`). Say "steering without them".
9. **[minor] The conclusion moves smoothing onto the wrong arm.** It says smoothing repairs the members-in-contact slug (`:467`). `oraclelp` smooths the touching-body oracle, not `posc`.
10. **[minor] The held-out seeds were not unseen.** Seeds 121–220 were run, and their results reported, in iteration 02's 20-seed robustness table. I confirmed that the `default` rows are identical across the two files. They are held out from tuning but not from inspection. Say so in `:307`.
11. **[minor] Statistical hygiene.**
    - There is still no multiplicity control (Holm, or at least a family statement) across 15 predictions and 32 equivalence tests.
    - The N-stratified estimate (CMH or a mixed model) asked for last round is missing.
    - "Unlimited light range, N = 20" is $+0 \pm 0$, a vacuous comparison, yet it is counted in "11 of 32" tolerated.
12. **[minor] Related work: Bjerknes et al.'s emergent-taxis analysis (SIS 2007, from memory) is still missing.** "Could not confirm the DOI" is not a reason to omit the paper closest to your dim-lamp question. Cite it with a URL to the proceedings, or say why it is excluded.

## Requests for the next version

1. Make a truth pass driven by grep. Every phrase RESPONSE.md says was removed must be absent from `slugbot.tex`, `README.md` and `site/`. Also fix `\iterNo`.
2. Lead with held-out or pooled estimates. Mark 59% as the tuning-seed figure.
3. Rerun `cycle_mech` on seeds 121–220, pre-registered. Drop any claim that does not replicate.
4. Add a dim-lamp control that keeps heading agreement but removes gradient information.
5. Report the broadcast effect pooled across N in the abstract, and give slug-phase airtime from `bytesSlug`.
6. Apply Holm to the pre-registered family. Add a stratified (CMH or mixed-model) estimate for the three headline contrasts.

## Questions for the authors

1. Why are own maps lower on held-out seeds at all four N, by 6 to 10 points? Is there a per-seed structure (arena layout, pacemaker placement) that makes seeds 11–110 easier? If so, the tuning disclosure matters more than you allow.
2. If the plane fit is replaced by a fit to a shared random field, how much of `dim`'s 52% remains?
3. Last round I asked for a pre-registered N = 200 prediction for lone phototaxis against own maps. Will you run it? It is still the cheapest test of whether the collective ever wins.

## Red pen

- **Abstract.** Delete "from physical contact alone". Replace "about twice as often" with the comparison against `dimind`, which is the honest control. Replace "4 to 9 points depending on swarm size" with the pooled estimate. Give the held-out headline. *Keep* "neither benchmark needs the collective yet". That sentence is why I trust the rest.
- **Intro, contributions (`:68–70`).**
  - Contribution 2: "show that precise geometry adds nothing" is too strong. Write "within about 5 points on held-out seeds".
  - Contribution 3: delete "does sense the gradient collectively".
  - Contribution 4: write "sublinearly in hop eccentricity", not in body size.
- **Related work (`:93`).** The neighbor-by-neighbor delta paragraph is good, and it is the strongest positioning paragraph you have written. Add Bjerknes et al. The sentence "our body is held together and measured by contact alone" repeats the compass omission; fix it.
- **Contract (`:100`).** "hardware-honest" becomes "hardware-motivated", as promised.
- **Lessons (`:159`).** Rewrite the last clause to match `:315`: a stable center, by memory or smoothing.
- **Outcomes (`:307–319`).**
  - Put the held-out paragraph *first*, then the original-seed table as the exploratory set.
  - Drop the 80-run "pooled success" sentence (`:311`), or move it to the end. It mixes seed sets for one arm only.
  - Mark Table `tab:mech` "original seeds only; unreplicated".
- **Dim lamp (`:357–361`).**
  - Name the agreement confound and add the control.
  - The untested explanation, that lone robots start at once, is cheap to test: give the lone baseline the same mound-settle delay.
- **Robustness (`:402–408`).** These are good, careful paragraphs. Remove the vacuous N = 20 unlimited-range comparison from the count.
- **Conclusion.** Replace "without them" and the smoothing sentence as in W8 and W9. Replace "about 11 bytes per second" with the slug-phase figure.
- **Code.** The `gind`/`gperm` branches are readable and correctly confined to the brain. That is good practice. Add a short comment that the per-robot RNG draws make the controls incoherent by design, or change them.
- **Hardware.** No change was requested here this round, and none was made. That is fine. Do not let the hardware section claim more than "a buildable starting point" until the bench numbers exist.

## What would make me proud

You are one experiment away from a paper I would send to DARS with my name on it, and it is not a new feature. It is replicating the mechanism table on the held-out seeds, and then letting the abstract say only what survives. Show me a dim-lamp result in which a slug that *agrees with itself* but has no information fails, while the fitted slug succeeds. Then "pooling" will be a finding and not a hope. Show me a response letter in which every "Done" can be checked with grep. Above all, find the task in open problem 6 where a lone robot cannot win, choose it before you run it, and accept whatever it says. The honesty in this draft is already rare, and the analysis now needs to be as careful as the writing.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | Negative results are stated honestly, but the abstract and contributions keep three wordings the response says were removed, lead with tuning-seed 59% (held-out 51%), read an N trend from noise, and quote a run-average airtime about 7× below slug phase. |
| A2 | Statistical and experimental rigor | 7 | Paired, pre-registered, TOST and held-out design is strong. The mechanism table is unreplicated on held-out seeds after seed artifacts of 4–9 points, the dim-lamp controls confound pooling with consensus, and there is no multiplicity or stratified analysis. |
