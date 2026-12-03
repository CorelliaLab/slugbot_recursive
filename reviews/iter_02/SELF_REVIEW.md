# Self-review: Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle

*December 2, 2026 · Claude Opus 5.5 reviewers, no memory of the project*

## How this review was made

Each review was written by a separate instance of Claude Opus 5.5 started fresh, with no memory of building this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in parallel on a read-only snapshot of the whole repository at commit 3c85292 (paper, simulations, experiments, hardware, site), following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute.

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

This round you did what I asked for: you answered criticism with experiments, and you wrote down the hypotheses before running them (`experiments/PREREG_iter02.md`). Three results are now well supported. Touch-only steering against own maps gives culminated share 25% vs 59%, paired Δ −33.8 (CI −40.2 to −27.4), with 28:0 discordant pairs. The `posc`/`win` oracles show that what matters is membership that outlasts contact (2/40 vs 23/40). And the lone-phototaxis arm beats the collective on both lamps, which the abstract now admits.

What keeps this at Major for ANTS/DARS:
- One headline control cannot fail: the dim lamp's "no fit" arm steers on a random heading.
- One number in the text is wrong: the robustness section says "10 seeds" where it has 20.
- Several sentences in the conclusion say more than Table `tab_mech` and Table `tab_dim` allow.
- A tuning confound I raised last round is still unanswered.

As a Frontiers perspective, it is close to Minor.

I verified the following on a writable copy (`/tmp/scratch2-advisor/repo`):
- `plot.py` regenerates every `paper/generated/tab_*.tex` byte for byte. The only `numbers.tex` lines missing are `\waveT` and `\snapComErr`, which need `record.mjs`.
- Three committed rows reran exactly: `oraclewin` N=20 seed 11 (culminated 0.40), `dim` N=20 seed 22 (0.60) and `dimnofit` N=20 seed 22 (0.45, front 3.26 r).
- I recomputed the per-N and pairwise effects quoted below from `experiments/results/*.json`.

### Strengths

1. **Honest framing of the negative result.** The abstract says "neither benchmark needs the collective yet" (`slugbot.tex:52`). Limitations repeats it, and the contribution list calls it "An honest baseline" (`:69`). Keep this. It is rare, and it is what makes the rest credible.
2. **Single-variable mechanism ablations that could have failed.** `oracleposf` rules out freshness. I recomputed `oracleposf − oraclepos` paired: −1.5 ± 4.6 points over 40 runs. `oraclewin` against `oracle` (23/40 vs 3/40) is exactly the test I asked for.
3. **Pre-registration with a disclosed peek.** The four single-seed probes are declared (`PREREG_iter02.md:3`), and H2b is reported as failed. That is how it should be done.
4. **Equivalence testing.** Margins were fixed in advance, and "tolerated" now means a TOST pass (`plot.py:489`). The 11/32 count is reported, not hidden.
5. **Reproducibility.** Every number is a macro, and the tables regenerate exactly.

### Weaknesses

1. **[major] The dim-lamp "collective sensing" control cannot fail.**
   - In `dimnofit`, slug steering falls through `g0=m.light||(P.gfit&&m.grad)||m.hd||m.rh` (`v4-relay-cycle.html:264`). With no bearing and no fit, `m.hd` is seeded from `m.rh`, a random heading drawn at slug onset (`:144`).
   - So H2a compares light information against no light information. It does not compare pooled sensing against individual sensing.
   - "The body senses collectively" (`slugbot.tex:357`) and the conclusion's "a light gradient none of its robots can see a direction in" (`:417`) are not shown. Your own `dimphoto` robots do find a direction in the same gradient, from their own time series, and do better (81%).
   - *Standard:* the control for collective sensing is a slug in which each robot steers on **its own** temporal gradient, the run-and-tumble rule inside the slug, with maps unchanged. A second control is the plane fit with levels permuted across map members. Only if the fit beats both may you say the body senses collectively.
2. **[major] Wrong seed count in the robustness section.**
   - `\robSeeds` is computed inside `tab_dim()` from the dim rows (`plot.py:618`), so it is 10 (`numbers.tex:386`).
   - The PDF prints "with 10 seeds" for Table `tab_robust`, whose rows are /20 and whose caption says 20 seeds (`slugbot.tex:370` vs `:378`; confirmed with `pdftotext`).
   - It is a small bug, but it lives in the section that makes the equivalence claims. *Standard:* compute it in `tab_robust()`, and add an assertion that the macro equals the row denominators.
3. **[major] The memory claims in the conclusion exceed Table `tab_mech`.**
   - "Remembered for a second or more" (`:417`) and the RESPONSE's "a second of memory is enough" both contradict the 1 s row: −6.2 points (CI −11.3 to −1.0), with success 22/40 vs 29/40 and McNemar 13:6.
   - An 8 s lifetime is also clearly worse: −7.7 (−12.6 to −2.8), 17/40, 15:3. So memory is non-monotone: both shorter and longer cost points.
   - The text's "within about 8 points … 4 s best" (`:313`) states this blandly. It never says that the CIs exclude zero, or that ttl8 cuts against a simple "more memory is better" story.
   - *Standard:* "about 4 s of memory is best; 1 s and 8 s each cost 6–8 points (CIs exclude 0)." Also give one sentence on why 8 s hurts. My guess is spurious members, which you can check with the `spurious` metric.
4. **[major] `posc` is not a single-variable change of membership.**
   - `oracle==='posc'` keeps the count K but moves the COM to the currently touching subset (`v4-relay-cycle.html:421`). When contacts flicker, the COM jumps.
   - The collapse may therefore reflect COM *jitter* as well as lost membership. `win` restores both memory and smoothness together.
   - *Standard:* add a no-memory touching-component oracle whose COM is low-pass filtered with a ~4 s time constant. If it recovers as `win` does, the mechanism is temporal smoothing, not membership. Until then, write "membership or smoothing over brief gaps".
5. **[major] The tuning confound is still unanswered.** Last round I asked (Q1) whether `front`, `settle`, `push` and `lag` were tuned on own maps. RESPONSE.md does not mention it, and `grep -i tun` finds nothing in RESPONSE, paper or AGENTS. The "own maps beat every exact-position oracle by ~5 points" puzzle (`:313`, open question 3) has an obvious explanation you have not ruled out. *Standard:* state how the parameters were chosen. Then either retune a small grid under `oraclepos`, or call the gap a possible tuning artifact.
6. **[major] The airtime claim compares a peak with an average.**
   - `bytesPerS` divides by the full 600 s run (`jobs.mjs:193`), most of which is feeding and streaming with few contacts.
   - "11 bytes/s per robot" (abstract; `:269`) is therefore a life-cycle mean. Meanwhile 11.1 kB/s is quoted for the 5 Hz default *in a slug*.
   - A channel must carry the slug-phase peak.
   - *Standard:* report the peak and the slug-phase airtime for `bcast` at N=50, and phrase the abstract's budget against that number.
7. **[major] "The cycle runs at 1 Hz broadcast" is unhedged in the abstract and conclusion.**
   - Equivalence holds only at N=50. At N=20 it is 8/20 vs 12/20 success, with a 90% CI of −15 to +4 (`tab_robust`).
   - The body text hedges correctly ("possibly more at small N", `:374`), but the abstract and conclusion do not.
   - *Standard:* "at N=50 it is within 10 points of the default; at N=20 equivalence is not shown."
8. **[minor] A stale Limitations sentence.** "The feeding stage is not part of any reported number" (`:402`) contradicts the new `food` row (+0.8) and RESPONSE M5.
9. **[minor] The rename is incomplete.**
   - "Against a no-map control" and "how much of an oracle's performance those maps recover" (`:93`) are v2 framing. Own maps now *beat* the oracle.
   - The table rows still read "Touch only, no map" (`tab_cycle`, `tab_dim`).
   - The conclusion's "without them, a quarter … culminates" (`:417`) forgets that touch-only robots still use maps for onset and culmination.
10. **[minor] Statistics hygiene.**
    - `ci()` falls back to z = 1.96 when n ∉ {2..10} (`plot.py:37,60`), so every 20- and 40-run CI labelled "95%" is a z-interval. At n=20 the t-quantile is 2.09.
    - Holm and CMH were declared "not done" (RESPONSE S4).
    - Effects are clearly heterogeneous across N. The photo advantage by N is +44.5, +32.3, +26.8 and +19.5 points (my recomputation), yet all CIs pool 40 differences as if they were i.i.d.
    - The "first slug forms twice as late" times (180 vs 90 s) are means over runs that formed a slug: 34/40 for refr0 against 38/40 for the default.
11. **[minor] The pre-registration has no verdict table.** H2 and H4 name no test or α. The paper never lists H1–H6 with "held / failed / partial". H4's ttl ordering holds on culminated share but not on success, where ttl1 and ttl2 are both 22/40. Commit 026b998 cannot be checked in this snapshot.

### Requests for the next version

1. The two dim-lamp controls in W1: individual temporal-gradient steering inside the slug, and a permuted-level fit. Pre-register both.
2. A filtered-COM touching-component oracle (W4).
3. Slug-phase and peak airtime for `bcast` (W6).
4. A pre-registration scorecard table: hypothesis, test, result, verdict.
5. Fix `\robSeeds`, the Limitations sentence, the `:93` framing and the conclusion's memory sentence. Add a `make check` that fails when a macro disagrees with its table denominators.
6. An N-stratified estimate for the headline contrasts: a CMH test, or a mixed model with N as a factor. Use t-quantiles for every n.

### Questions for the authors

1. How were the Eq. 1–2 constants chosen, and on which arm?
2. The photo advantage shrinks with N in every step (44 → 20 points). Will you pre-register an N = 200 prediction for photo against own maps? It is the cheapest test of whether the collective ever wins on this benchmark.
3. Why does an 8 s lifetime hurt? Is it spurious members (`spurious` share), or slower response to real departures?
4. In `dimnofit`, N=20 seed 22, a random-heading slug ends with its front 3.3 r from the lamp. How often does a random heading still satisfy the 5 r front criterion? Does this make the secondary endpoint close to definitional at small arenas?

### Red pen

- **Title.** "Steer a Robot Swarm" is too strong. You steer 2.1 slugs per run, and the first body is a median 26% of N (`:311`). Use "steer the slugs of a robot swarm", or lead with the contact-gossiped map.
- **Abstract.**
  - Good: culminated share leads, and the negative baseline is stated.
  - Fix: "true contact membership remembered for a few seconds recovers most of the loss" also changes COM smoothness (W4). Write "membership, or smoothing, over brief gaps".
  - "Body that fits the light gradient" is fine as written, provided Sec. 7.1 stops calling it collective sensing.
  - Put the N=50 qualifier next to "1 Hz broadcast".
- **Contributions (`:66–73`).** Bullet 2's "what matters is which robots a robot counts as its body" needs "or how smoothly" (W4). Bullet 4 is properly hedged now. Keep it.
- **Related work.** It is much better. The "What is new" paragraph still ends on v2's oracle-recovery framing (`:93`). Rewrite its last two sentences around the paired touch-only contrast and the membership ablations. BEECLUST is named as "a strong baseline" (`:83`) but never run, and it is the obvious second baseline after phototaxis.
- **Sec. 6.2 Cost (`:269`).** "Several Mbit/s" is per-slug-phase, while "11 bytes/s" is a whole-run average. Use the same window for both.
- **Sec. 7 (`:309`).** "Exact positions do not help" is right. Add "(and do slightly worse, possibly a tuning artifact)".
- **Sec. 7, mechanism paragraph (`:313`).**
  - "Changes nothing (21 of 40 …, against 52% before)" mixes a count with a percentage. Write 21/40 vs 21/40.
  - Report the 1 s and 8 s CIs in the text.
- **Sec. 7.1 (`:357`).** Delete "The body senses collectively". Replace it with "the slug uses the light readings pooled on its map". The collective claim waits for Request 1.
- **Sec. 7.2 (`:370`).** The seed count is wrong (W2). Also say once, in the text, that the 95% intervals are z-based.
- **Limitations (`:402`).** Delete the feeding sentence. Add the tuning confound.
- **Conclusion (`:417`).** Rewrite three clauses:
  - "Without them": change to "steering without them".
  - "A second or more": change to "about four seconds".
  - "None of its robots can see a direction in": delete. Your lone robots do see one.
- **Figures.** Fig. 6's left panel (success with Wilson CIs) is the secondary endpoint, and it takes the most visual weight. Make the middle panel, culminated share, the large one.
- **Hardware.** The paper makes no new hardware claim this round, which is appropriate. The bench sheet (S5) is still absent, and "1.5 s pauses" remains a simulation requirement, not a measurement. Say that in the abstract's "robots must stop to hear".

### What would make me proud

- A dim-lamp result that survives its strongest control. Either the fit beats individual steering inside the slug, or you write plainly that the slug uses pooled readings but gains nothing from pooling. Both are publishable. Only the first is a collective-sensing claim.
- A mechanism paragraph that separates membership from smoothing with one more oracle. It would then predict the ttl non-monotonicity rather than merely report it.
- An N=200 pre-registered photo-vs-maps run. The trend you have is the most interesting thing in the tables, and you have not said a word about it.
- A conclusion where every clause can be traced to a table cell by a reader with `numbers.tex` open. You are perhaps four sentences away from that.

You have built the most reproducible project I have reviewed in this loop. Every row I reran matched to the last digit. Hold the prose to the same standard as the code.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 7 | Abstract is honest about the baseline, but the conclusion overstates memory ("a second or more"), collective sensing and the 1 Hz budget, and the text prints a wrong seed count. |
| A2 | Statistical and experimental rigor | 6 | Paired, pre-registered, TOST and single-variable oracles, but the dim-lamp "no fit" control cannot fail, `posc` confounds membership with COM jitter, the tuning confound is open, and CIs are z-based and pooled across heterogeneous N. |

---

## 2. Reviewer 2 (Hostile expert)

*Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points.*

**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

### Summary

Simulated disk robots run a scripted *Dictyostelium*-style cycle: starve, relay clicks, mound, slug toward a lamp, culminate, disperse. Each robot keeps a private map of its body. The map is built from contact lists tagged with compass bearings and gossiped to robots it touches. Headline: 59% of the swarm culminates on own maps against 25% with touch-only steering (40 paired runs). The revision adds a lone-phototaxis baseline, a dim-lamp task, a 1 Hz broadcast mode, single-variable oracles and a pre-registration.

The revision answers last round's requests, and it answers my central question against itself. A robot that ignores the collective and drives at the lamp culminates **89%** of the swarm (+30.8 points, all 40 pairs). On the dim lamp, run-and-tumble beats the slug by 29 points. The authors now say neither benchmark needs the collective (`slugbot.tex:52`, l.315). I credit the honesty. But a full paper at ANTS/DARS has to show that its mechanism is useful for something, and this one says, in its own abstract, that it has not found that task. My probes below show the obvious rescue does not work either. A lamp that most robots cannot see still favours the lone robot. And the "buildable" radio budget fails at the one swarm size the authors did not test.

### Strengths

- The response holds up where I checked it. The `photo`, `bcast`, `oracleposc`, `oraclewin` and `refr0` arms exist in `experiments/jobs.mjs:139–149` and match the tables. Re-running `lampnoisy` at N = 50 reproduced the committed rows exactly. `test_contract.mjs` passes, including the negative control.
- The pre-registration (`PREREG_iter02.md`) was written before the runs, discloses its pilot probes, and reports the failed H2b as a failure.
- The broadcast frames are small. In my instrumented life cycles at N = 50 and 80, the mean frame was 41–71 B and the largest 301 B. The airtime concern from last round is largely resolved.

### Weaknesses

1. **[critical] The collective loses every task in the paper, and the obvious rescue also loses (my probe).** The authors write that a touch-first collective "could offer … a body that holds together where line of sight fails" (l.402). The repo already has that condition: `lampnoisy` (30 r range, 30° bearing noise), where much of the N = 50 arena cannot see the lamp. I added `photo` under the same lamp (`over: {lrange: 30, ln: 30}`), N = 50, seeds 11–110, paired with committed `lampnoisy` rows:

   | Arm (short, noisy lamp) | Success | Culminated | First culmination |
   | --- | --- | --- | --- |
   | Own maps (committed) | 3/10 | 42.6% | 97–587 s |
   | Lone phototaxis | **7/10** | **56.6%** | **47–53 s** |

   The paired difference is +14.0 points (bootstrap 95% CI +4.2 to +23.4), and 9 of 10 pairs favour the lone robot. With a lamp a third as visible, the lone robot does as well as own maps do with the *full* lamp (−3.8, CI −13.8 to +6.8). The baseline is also handicapped. It still uses the maps for slug onset and the culmination trigger (l.307), and nothing in it is tuned. An untuned, half-collective baseline wins on the bright lamp, the dim lamp and the short lamp.

2. **[critical] "Maps do real work" rests on one weak control, and a different map-free controller beats the maps by 30 points.** The conclusion says "without them, a quarter of the swarm culminates instead of more than half" (l.417). "Without them" means only `nomap`, which reuses Eq. 1 constants with a "blob" of n+1 contacts (`v4-relay-cycle.html:267`). Last round's request for a map-free controller tuned in its own right (my Req. 6) is not mentioned in RESPONSE.md. Meanwhile `photo` also steers without the map and reaches 89%. The defensible claim is narrower: given this slug controller, the map beats this touch heuristic. That is a statement about a controller the authors designed, not about what maps contribute to a swarm.

3. **[major] The mechanism story contradicts the paper's own design lesson, and the oracles hint at controller-to-estimator overfitting.**
   - Sec. 4.1 says counting robots that had left caused runaway breakaways, and "measuring the COM over robots still attached fixes it" (l.159).
   - Sec. 7 finds the opposite. The oracle whose COM covers exactly the map members still attached (`oracleposc`, `v4-relay-cycle.html:421`) collapses to 2/40 (−27.5 points). "The map's value lies in the robots it counts that are not touching right now" (l.313).
   - Both cannot be the general rule. A simpler reading fits the data: stale members bias the COM backward and act as an extra leash on a controller whose constants were tuned with that bias present.
   - The exact-position oracle is significantly *worse* than the estimate: −5.0 points, CI −9.1 to −0.9. The abstract calls this "do not help". The authors admit they cannot explain it (l.313, Open Question 3).
   - Every lifetime away from the 4 s default (1, 2 and 8 s) and the 1 s refractory variant lose points (Table 7). When truth loses to the estimate and every default sits at the optimum, the controller has probably been tuned to the estimator's artefacts. "Membership that outlasts contact" is one story among several.
   - The matched-timeout oracle (my W5 last round) is still "not done".

4. **[major] The buildable radio budget is shown at one size out of three.** The abstract says "The cycle runs at 1 Hz broadcast gossip" (l.52). Table 7 shows equivalence at N = 50 only; N = 20 is not shown equivalent (−6 ± 11). I ran `bcast` at N = 80 (seeds 11–110, paired with committed `default`):
   - culminated share 41.1% vs 55.1%, a paired −14.0 points (CI −24.2 to −4.5);
   - success 2/10 vs 6/10, with 9 of 10 pairs worse.

   Every mechanism, oracle and dim-lamp result is at 5 Hz unicast, the rate that l.269 says no cheap radio carries. So the paper's science lives at an unbuildable rate. Its buildable rate holds at one N and fails at the larger size I tested.

5. **[major] The maps are still not "built only from contact", and the phrase appears in the intro and conclusion.** Every edge bearing is θ_ij = ψ̂_i + k_ij π/4 from a compass shared by all robots (Sec. 6.1, l.245, "only positions, not orientations, need solving"). That shared frame is what removes the orientation problem in cooperative localization. Yet l.63 ("the maps they steer by are built only from contact"), l.417 ("maps built only from contact") and the title still say "from contact". The limitations do concede it (l.402). Compass bias of 30° costs 6–8 points, and no condition tests a spatially correlated disturbance (S1, "not done").

6. **[major] Hardware-honest channels: one fix from last round is absent, and the claims about it are wrong.**
   - *Lamp range.* The lamp range still has no effect at N = 20 ("Unlimited light range", +0 ± 0, Table 7). The arena scales with N (`area=P.n*90`, `v4-relay-cycle.html:370`), so every point of the N = 20 arena lies within 60 r of the lamp. Contribution 5 (l.71) still advertises "the lamp has a finite range". RESPONSE.md does not mention this point (my W4).
   - *Occlusion.* No occlusion of light or sound exists anywhere in the sim (grep: none). An interior robot in a 50-robot mound reads a clean lamp bearing. So **each robot carries the task's answer individually**, and the map is used only for cohesion. That is why every lone baseline wins.
   - *Deafness.* Deafness keys on the robot's own commanded speed plus 0.01·|ω| (`v4-relay-cycle.html:434`), so a robot turning in place at 60°/s hears clicks.

7. **[major] The success endpoint is near-tautological, and under a stricter test the slug barely arrives.** The at-site flag is I ≥ 0.5 after quantization, which fires within about 5.3 r. Culmination needs 20% of the map flagged. "Front within 5 r" then follows almost automatically (37/40 at the 0.3 share, Table 6). Tighten to 3 r and own maps succeed in **2/40** at the 0.5 share; lone phototaxis succeeds in 16/40 (`tab_thresh`). The first culminating body is a median 26% of N, and N = 80 runs average 3.9 slugs. "Steering a swarm" here means several small slugs creeping to the edge of a disc.

8. **[major] The statistics now support direction, but not the scope of the claims.**
   - Comparisons: about 53 paired comparisons across Tables 5, 7, 8 and 9, with no multiplicity correction. Holm was requested and is "not done" (S4).
   - Equivalence margin: TOST uses ±10 points. That is a third of the entire maps-vs-touch effect (−33.8), so "tolerated" is a generous label.
   - Seeds: the dim-lamp and life-cycle tables use 10 seeds per N. The paper itself says that is too few to read a trend in N (l.317), yet the broadcast claim reads exactly such a trend (equivalent at 50, not at 20).
   - Pre-registration: prediction 4 predicted `ttl1 < ttl2 < default`. Observed `ttl1` = `ttl2` (22/40 each) and `ttl8` < `ttl1` in culminated share. The text reports "4 s best" and does not note the partial failure.

9. **[major] The scaling "result" is a curve fit that cannot identify its variable.** The fit is f* ∝ h^0.61 T^−1.06 over 12 (N, T) cells with 5 seeds each, and log N fits equally well (R² 1.00 both, l.286). In a packed 2-D disc h ∝ √N, so the fit cannot tell "√h" from "N^¼". The authors concede that the separation "remains open". A law that cannot be told apart from swarm size is not a contribution to list in a full paper.

10. **[minor]**
    - Lone-phototaxis "Slugs" is 0.0 at N = 20 and 35, yet "Joined" is 100% (Table 5). The "joined/slug" vocabulary means different things in different arms.
    - The video, GIFs and hardware figures are still from v1/v2.
    - The AI is listed as an author. From memory, Springer (LNCS, which publishes ANTS) and Frontiers both state that LLMs do not meet authorship criteria. Check before submission; it is a desk-reject risk.

### Requests for the next version

1. Pre-register and run a task with a clear reason why one robot cannot solve it alone: occluded lamp, pushing a load, or a gradient below single-robot SNR over the full horizon. Beat **tuned** lone and BEECLUST baselines on it (W1).
2. Make every lone baseline fully lone, with no map-based onset or culmination, and tune it as carefully as the slug (W1, W2).
3. Build a map-free steering controller tuned in its own right; until then, drop "without them" from the conclusion (W2).
4. Re-run the mechanism table at 1 Hz broadcast, and extend `bcast` to N = 80 and 120 with 20 seeds (W4).
5. Add light and sound occlusion, and fix the arena-to-lamp-range ratio so that range binds at every N (W6).
6. Remove "built only from contact" from the title, introduction and conclusion, or justify it against the compass (W5).
7. Reconcile Sec. 4.1 with `oracleposc`, and test a matched-timeout membership oracle. Test the tuning hypothesis by retuning the controller on the exact-position oracle (W3).
8. Apply Holm (or another FDR control) across the reported comparisons, and report the pre-registered predictions that failed as failed (W8).

### Questions for the authors

1. If lone phototaxis wins with a 30 r lamp and 30° noise, which observable property of a task would make the map necessary? Can you name it before running it?
2. How do you reconcile l.159 ("measuring the COM over robots still attached fixes it") with `oracleposc` collapsing to 2/40?
3. Were the slug constants and the 4 s lifetime chosen on own-map runs? If so, why expect the oracle to do as well?
4. Why does the abstract say the cycle "runs at 1 Hz broadcast" when equivalence is shown at one of two tested sizes?
5. Why does the title say maps are built "from contact" when every edge bearing comes from a compass shared by all robots?

### Why this should not be accepted

1. **No demonstrated function (W1).** On every task in the paper, including the short-lamp condition I added, a robot that ignores the collective does better, sooner. The paper's own abstract concedes this. An ANTS/DARS full paper needs at least one task where its mechanism earns its keep.
2. **The core causal claim is weaker than stated (W2, W3).** "Maps do real work" is shown against one strawman controller, while another map-free controller is 30 points better. The mechanism account contradicts the paper's own design lesson, and ground truth loses to the estimate.
3. **The science runs at an unbuildable rate (W4).** The buildable budget holds at N = 50 only and loses 14 points at N = 80.
4. **The channels make the task individually solvable (W6).** There is no occlusion, and every robot carries a lamp bearing. The "finite range" is a no-op at the smallest N.
5. **Novelty is a combination of known parts, and the closest neighbours are still missing (R2 below).** The paper itself says "each ingredient has precedent" (l.93), and the scaling law cannot separate h from N (W9).

**On positioning (R2).** Related work has improved. Parhizkar, Winfield and Nembrini, Baldassarre, Aragues and Berdahl are now cited, and l.93 states a delta against each. But the closest neighbours of the novelty claim, "the graph being measured is the graph that carries the messages", come from modular and self-reconfigurable robotics, and none is cited. From memory, unverified:
- distributed localization of modular robot ensembles from contact-only neighbour relations (Funiak et al., RSS 2008 / IJRR 2009);
- Robot Pebbles and Miche, where messages pass only between touching modules to form shapes (Gilpin, Rus et al., ~2008–2010);
- amorphous computing and field-calculus aggregate programming, where centroids and gradients are computed by local gossip on the neighbour graph (Abelson et al. 2000; Beal and Bachrach 2006; Bachrach, Beal and McLurkin 2010);
- compass-based heading sharing in swarm flocking (Turgut et al. 2008), the closest precedent for a shared compass frame;
- consensus centroid estimation (Olfati-Saber and Murray 2004), which gives the COM with O(1) state rather than O(N) link state;
- Bjerknes, Winfield and Melhuish's emergent taxis (~2007).

Against these, a contact-gossiped map is an engineering combination. Its only measured advantage is over a touch heuristic the authors wrote themselves.

### What it would take to change my mind

- A task chosen and pre-registered before it is run, on which own maps beat tuned, fully lone and BEECLUST baselines by a paired CI that excludes zero, at N ≥ 50.
- The map-vs-control result reproduced against a tuned map-free controller, and at 1 Hz broadcast across N = 20–80.
- A mechanism account that survives a matched-timeout oracle and a controller retuned on ground truth, and that agrees with Sec. 4.1.
- Related work that places the delta against contact-only modular-robot localization and aggregate programming.

*Probes (scratch copy `/tmp/scratch2-reviewer2/repo`, driver `/tmp/scratch2-reviewer2/probe.mjs`, rows in `/tmp/scratch2-reviewer2/probe_rows.json`):*
- `photo` with `over: {lrange: 30, ln: 30}`, N = 50, seeds 11–110;
- `bcast` at N = 80, seeds 11–110;
- `lampnoisy` N = 50, re-run as a reproducibility check (exact match).

Pairing and bootstrap CIs were computed in Python against the committed JSON. Broadcast frame sizes came from wrapping `BRAIN.step` over 600 s life cycles (N = 50 and 80, seeds 11 and 22; `/tmp/scratch2-reviewer2/frames.mjs`). `test_contract.mjs` passed.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 4 | The code-level contract holds, but no occlusion lets every robot carry the answer. Lone baselines win every lamp, including my short-lamp probe (+14 points), and the buildable budget loses 14 points at N = 80. |
| R2 | Novelty and positioning | 5 | The delta is now stated neighbour by neighbour, but it is a self-described combination of known parts. Contact-only modular-robot localization and aggregate programming are uncited, and the authors' own baselines show no functional advantage. |

---

## 3. The Champion (Ally reviewer)

*Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review.*

**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

### Summary

Simulated robots run a *Dictyostelium*-style cycle: starvation, click relay, streaming, mound, slug, phototaxis, culmination, stalk and spores. Every decision sits behind a test-enforced sensing contract. Each robot builds a private map of its body from contact lists, with compass bearings, that are gossiped only between touching robots. This iteration adds:
- a lone-phototaxis baseline and a pre-registered dim-lamp task;
- single-variable mechanism oracles (freshness, current contact, remembered membership);
- refractory-period and food ablations;
- a broadcast radio mode at about 11 B/s per robot;
- TOST equivalence margins.

The headline is now stated honestly:
- On own maps 59% of the swarm culminates, against 25% with touch-only steering (paired −33.8, CI −40.2 to −27.4; McNemar 28:0).
- An exact-position oracle restricted to robots currently in contact collapses (2/40 succeed).
- The true contact body remembered for T recovers most of the loss (23/40).
- A lone robot beats the collective on both lamps (89% and 81% culminated).

I checked the RESPONSE against the committed JSON and ran one fresh-seed probe (Weakness 3).

### Strengths

1. **The mechanism result is real, clean and transferable.** Table `tab_mech` (`paper/generated/tab_mech.tex`) does what I asked for last round. Three oracle arms each change one thing:
   - exact positions refreshed at map rate: 21/40;
   - exact positions of map members in contact only: 2/40, −27.5 points, McNemar 27:0;
   - the true touching component unioned over the last T seconds: 23/40, −5.8.

   I read the oracle code (`sims/v4-relay-cycle.html:420–423`). `posc` keeps the full map count `K` and only drops non-contact members from the COM, and `win` uses true positions of remembered members. So the contrast isolates COM *membership* from size and geometry. The resulting claim is: "what a reshaping body needs from a distributed estimator is membership hysteresis, not accuracy." That claim is new, falsifiable, and survived a control that could have sunk it. It applies to any gossip-based centroid or consensus estimator in a body whose contact graph is constantly rewiring.

2. **The authors ran the baseline that could embarrass them, and reported it in the abstract.** The `photo` arm beats own maps in all 40 pairs (+30.8, CI +25.8 to +35.7). The dim-lamp H2b fails as pre-registered (`experiments/PREREG_iter02.md:3,10`), including the disclosure of four single-seed probes run before the design was frozen. This is unusually good scientific conduct. It also turns the paper's open problem ("a task the collective must win") into a well-posed challenge for the field rather than a hidden weakness.

3. **Dim-lamp H2a is a genuine collective-sensing result.** The plane fit across the map raises culminated share from 25% to 52% (paired −26.3, CI −38.6 to −14.1; `tab_dim.tex`). The same maps that hold the body together let it read a gradient that gives no robot a bearing. This links the work to Berdahl et al. 2013 and Winfield and Nembrini 2012, and it is the result the collective-sensing literature will care about.

4. **The biology now bites.** A refractory period of 0 s costs 24.3 points (11/40), and the first slug forms at 180 s against about 90 s. The excitable-medium relay therefore does functional work rather than decoration.

5. **The hardware path is concrete.** Broadcast gossip at about 11 B/s per robot is equivalent within ±10 points at N = 50 (90% CI −9 to +1). "Robots must stop to hear" is quantified (`tab_robust`: no pauses drops N = 20 sharply). A builder knows what to measure first.

### Weaknesses

1. **[major] The title and contribution list still sell the life cycle; the significant result is the mechanism.** The title says maps "steer a robot swarm through a slime-mold life cycle". On the paper's own primary endpoint, the life cycle *loses* to robots that skip it (`photo`: slugs 0.0 per run in my tabulation of `cycle_outcomes.json`). In successful runs the first body holds a median 26% of N, across 2.1 slugs. A reader who stops at the title will think the cycle is the achievement. ANTS/DARS reviewers will cite the membership-memory finding, the contact-gossip map and the dim-lamp collective sensing. The paper's framing has not yet caught up with its own evidence.

2. **[major] The strongest results still arrive late, and Sec. 4 contradicts them.**
   - Sec. 4 ("From blob to slug") points to a v1 idealized-sim appendix.
   - The "Lessons" list (`slugbot.tex:153–165`) appears before any outcome. One of its bullets says: "When the COM counted robots that had already left, their departure dragged the COM forward and triggered a cascade. Measuring the COM over robots still attached fixes it" (`slugbot.tex:159`). That is close to the *opposite* of the headline mechanism, where counting robots not currently attached is what makes the cycle work and `posc` collapses.
   - The two can be reconciled (v1 used the true COM with no lifetime; "already left" versus "briefly out of contact"), but the paper never does so. A careful reader will stumble here.
   - RESPONSE S3 admits the restructure was only partial.

3. **[minor, but worth resolving] The roughly 5-point "own maps beat every oracle" gap may be partly a development-seed effect.** Every single-variable change to own maps loses 4–8 points in `tab_mech`, including lifetimes 1, 2 and 8 s and both exact-position oracles. Open question 3 asks why. In `cycle_robust.json` I compared each of the 13 mild stress arms against the default on the 10 original seeds (11–110) and on the 10 fresh seeds (121–220):

   | | Mean paired Δ (points) |
   | --- | --- |
   | Original seeds | −5.9 |
   | Fresh seeds | −0.1 |

   - In 22 of 26 arm × N cells the arm looks worse on the original seeds.
   - The seed-cluster bootstrap of the difference is −5.8 (95% CI −15.4 to +2.7), so this is suggestive, not significant.
   - The default culminates less on fresh seeds (0.47 vs 0.56 at N = 20; 0.54 vs 0.60 at N = 50).
   - I then ran `oraclepos` on the 10 fresh seeds at N = 20 and 50 (my script `/tmp/scratch2-champion/probe.mjs`; default rows taken from `cycle_robust.json`, and seed 121 reproduced exactly). The pooled paired Δ is **−1.6 (95% CI −9.2 to +6.1)**, against −5.0 on the original seeds.

   This does not threaten the big effects (−27.5, −33.8). It does suggest that the defaults fit seeds 11–110 slightly, and that open question 3 may simply dissolve.

4. **[minor] The Limitations section contradicts the new food ablation.** It says "All outcome runs start from a starving swarm, so the feeding stage is not part of any reported number" (`slugbot.tex:402`). The `food` arm of `tab_mech` (food0 = 3, +0.8 points), and RESPONSE M5 ("Feeding is therefore now part of a reported number"), say otherwise.

5. **[minor] The figures do not carry the claims.**
   - Fig. 6 (`fig_cycle_outcomes.png`) shows 7 arms × 4 N with overlapping Wilson bars. That invites the per-N reading the text forbids.
   - The mechanism result, the paper's best, has no figure at all, only Table `tab_mech`.
   - The `oracle` arm (touching component, no memory), which the text uses as the "no memory" anchor, is not in the figure.

6. **[minor] "A second of memory is enough" (RESPONSE M4; conclusion: "a second or more") is a little strong.** Lifetime 1 s costs −6.2 points (CI −11.3 to −1.0) and drops success from 29/40 to 22/40. "A few seconds, with 4 s best" is what the data show.

7. **[minor] The abstract is dense.** It contains eight numbers and five ideas. The final "This is a perspective" sentence still fights the ANTS/DARS framing, and the first-page footer ("recursive review, iteration 02") distracts a new reader.

### Requests for the next version

1. Reframe the title and contributions around the mechanism (Fix 1 below).
2. Reorder the paper: contract → map → maps vs touch-only vs oracles → mechanism → dim lamp and baseline → scaling → hardware → life cycle and biology table. Reconcile or remove the "Runaway breakaways" lesson.
3. Add one paired-difference forest plot covering all arms against own maps, with Δ culminated share and 95% CI, pooled over N.
4. Report the dev-seed versus fresh-seed check. Either re-run `tab_mech`'s key oracles on fresh seeds, or soften open question 3.
5. Fix the Limitations feeding sentence and the "a second" wording.

### Questions for the authors

1. Were the default parameters (T = 4 s, refractory, settle time, thresholds) tuned while watching seeds 11–110? If so, say so, and treat seeds 121–220 as the held-out set.
2. How do you reconcile the "Runaway breakaways" lesson (drop departed robots from the COM) with `posc` collapsing? Is the difference that "departed" means gone for longer than T?
3. Does the dim-lamp plane fit still help under the broadcast radio budget? The light level travels in the entries, and that is the configuration a builder would run.
4. In `photo`, robots never enter the slug stage (maxSlugs ≈ 0). Is the culminated-share endpoint then measuring arrival at the lamp rather than anything the life cycle is for? If so, say so: it strengthens the case that a different task is needed.

### The case for acceptance

Swarm robotics has many aggregation rules and many cooperative-localization schemes, but few results about what a *deformable* collective needs to know about itself. This paper provides one, and it backs it with oracles that each change a single thing.

A collective whose contact graph rewires constantly does not need accurate geometry. It needs a sense of membership that persists through brief losses of contact:
- Give robots perfect positions of only the robots they currently touch, and the cycle collapses (2/40).
- Give them the true touching body remembered for a few seconds, and it nearly recovers (23/40).
- The gossiped map, with entry lifetimes, supplies exactly that hysteresis for free.

This is a design principle that carries over to Kilobot-style self-assembly, modular and particle robots, and any gossip-based centroid estimator (Aragues et al. 2012) used for control rather than estimation. It also explains *why* message lifetime, normally treated as a nuisance parameter, sits at an interior optimum (Table `tab_mech`: 1, 2 and 8 s all lose to 4 s).

Around that core:
- a contact-only map lets a body read a light gradient that gives no robot a bearing (+26 points);
- an excitable relay's refractory period demonstrably matters (−24 points without it);
- the rate scaling and the 11 B/s broadcast budget make it buildable.

Above all, the authors pre-registered and published a baseline that beats them. Venues should reward that, and the field is better served by an honestly bounded mechanism paper than by another unqualified "bio-inspired swarm does X". The remaining problems are framing, ordering and one consistency fix. None needs a new system, and only one optional item needs new runs.

### Fixes that get this over the line

In priority order, smallest first:

1. **Retitle and re-lead (text only, highest leverage).** For example: "Contact-gossiped body maps give a deforming robot collective membership that outlasts contact". Make the first contribution bullet the oracle ladder (posc 2/40 → win 23/40 → own maps 29/40). Make the second bullet the dim-lamp collective sensing. Keep the lone-robot baseline as the third bullet, framed as the open challenge. The life cycle becomes the testbed, not the claim.
2. **Move Sec. 4 and the Lessons list to an appendix, and fix `slugbot.tex:159`** (text only). Either delete the "Runaway breakaways" bullet or add one sentence reconciling it: "robots gone longer than T" versus "briefly out of contact".
3. **One forest-plot figure of paired Δ for every arm** (re-plotting only). It replaces Fig. 6 in the main text, makes the 28:0 and 27:0 contrasts visible at a glance, and kills the per-N temptation.
4. **Re-run `default`, `oraclepos` and `oraclewin` on seeds 121–220 (about 120 runs, about 30 min on 4 cores).** If the roughly 5-point gap vanishes, as my 20-run probe hints (−1.6, CI −9.2 to +6.1), delete open question 3 and state that the defaults were chosen on seeds 11–110. That is a cheap win in credibility.
5. **Correct the two small inconsistencies** (feeding in Limitations, "a second" of memory) and drop "This is a perspective" from the abstract for the ANTS/DARS version.

A BEECLUST arm and a task the collective must win remain the natural next paper. This one does not need them if it claims the mechanism rather than the cycle.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 7 | The membership-hysteresis mechanism (posc 2/40 vs win 23/40) and contact-map collective sensing are citable and true; the title's life-cycle claim is weakened by a lone robot winning on both lamps. |
| C2 | Clarity and narrative | 6 | Prose is honest and readable, but the best result still comes after v1-era material, a Lessons bullet contradicts it, and no figure shows the mechanism or the paired effects. |

---

## 4. The Builder (Industry engineer)

*Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off.*

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about real-world readiness, not whether this passes academic review. I build small robots, firmware and cheap sensor boards. I checked what I could count or run, and I skipped math I couldn't follow. Title paraphrased from the abstract.*

### Summary

The robot is a 200 mm mecanum puck. It has a Velostat bumper ring read through a mux, an ESP32-S3, and an LED ring. The decentralized build adds a BNO085, two INMP441 mics, a piezo, four phototransistors and a floor sensor. The BOM comes to $121 (camera-assisted) or $164 (decentralized), and I re-added `hardware/bom.csv` and got $121.31 and $164.07. In simulation, the swarm runs a *Dictyostelium* cycle on maps that each robot builds from gossiped contact lists.

This round answered the two things I pushed hardest on last time:
- **A buildable radio mode now exists in the sim and runs the whole life cycle** (`bcast`, `sims/v4-relay-cycle.html:212`, `:436`).
- **Neighbour-motor deafness is modelled** (`deafnb`, `:390`).
- Compass-bias rows, short/noisy-lamp rows and 15% pairing-error rows were added at N = 50 with 20 seeds (Table 7, `paper/generated/tab_robust.tex`).
- DESIGN.md's self-contradictions are fixed, and it now states the floor area per N (`hardware/DESIGN.md`, "Floor area").

That's real progress, and the radio question is now basically settled in the project's favour.

Two things haven't moved:
- **Nothing has been built or measured, four iterations running.** `RESPONSE.md` S5: "Not done (no hardware)."
- **Each hardware stress is only ever tested alone.** I ran the stresses together, and the cycle loses about 20 points of culminated share. At N = 50 success falls from 13/20 to 2/20. The paper's "a few points at most" reading of each row doesn't survive the stresses compounding.

### Strengths

1. **The broadcast radio is a sane model of ESP-NOW.** It sends one frame per period holding only unsent entries, refreshes its own entry every T/2, and the frame is kept only by robots whose own contact list holds the sender (`:207`, `:212`, `:436`). The frame is sent only when the robot touches someone and has something new. That is close to how I would write the firmware. At 1 Hz / 8 s it runs the full cycle: 12/20 against 13/20 at N = 50, equivalent within ±10 points (Table 7). My combined runs measured 10–11.5 payload bytes/s per robot, matching `\bytesBcastFifty` = 11.
2. **Deafness from a touching neighbour's motors is now charged.** It costs 9/20 vs 12/20 at N = 20 and 10/20 vs 13/20 at N = 50, and the paper says "not shown harmless" (`slugbot.tex:372`). That's honest.
3. **Equivalence margins were set before the runs.** "Tolerated" now means a paired 90% CI inside ±10 points (`slugbot.tex:370`). That's the bar I'd want before telling a hardware team "don't worry about X".
4. **The design doc is coherent again.** The v3 header is in place, the "well within ESP-NOW" line is gone, and the airtime paragraph and the broadcast paragraph agree. The floor-area paragraph does the arithmetic I asked for (0.9 m² per robot, 18 m² for 20) and admits that the 9 m² camera arena holds about 10 robots.
5. **It reproduces.** My `default` runs at N = 20, seeds 11 and 22, match committed `cycle_robust.json` exactly (culminated 0.40 and 0.55, success false and true).
6. **It is candid about the business case.** The abstract says a lone robot heading for the lamp beats the collective on both lamps. An industry reader needs that sentence, and it's there.

### Weaknesses

1. **[major] Hardware stresses are tested one at a time, and they compound.** A real robot gets all of them at once. I ran one combined condition, `{bcast:1, mhz:1, ttl:8, deafnb:1, yb0:15, pairerr:5, lrange:30, ln:30}`: the buildable radio, neighbour deafness, the compass bias the paper calls tolerated, the pairing error the paper calls tolerated, and the short noisy lamp I asked about last round. I used the 20 committed seeds, paired against the committed defaults (scripts in `/tmp/scratch2-builder/`, `one.mjs`, `combo.jsonl`):

   | Condition | N = 20 success | Culminated | Δ paired (95% CI) | N = 50 success | Culminated | Δ paired |
   |---|---|---|---|---|---|---|
   | Default (committed) | 12/20 | 51% | — | 13/20 | 57% | — |
   | All stresses | 5/20 | 32% | −18.8 ± 15.3 | 2/20 | 37% | −20.0 ± 7.9 |
   | All except the lamp stress | 9/20 | 44% | −7.0 ± 9.8 | 6/20 | 45% | −12.3 ± 7.4 |

   Compare that with the outcome table (`tab_cycle.tex`). Touch-only steering with ideal channels culminates 34% at N = 20 and 20% at N = 50 (10 seeds, not paired with mine, and not itself stressed). So under realistic combined stress at N = 20, the map's advantage over touch alone is roughly gone. At N = 50 some of it survives. Under combined stress, Sec. 7.2's sentence "A buildable radio budget therefore costs a few points at most" (`slugbot.tex:374`) is true only of the radio alone. This needs a "realistic hardware" row in Table 7. I'd also run the own-map vs touch-only comparison again under it, because that comparison is the paper's main claim.
2. **[major] Zero bench data.** `skin`, `tnoise`, `tthr`, `brake`, `bnoise`, `hear` range, `deaf` threshold, pairing error and compass bias are all guesses. The paper says so (`slugbot.tex:402`). After four rounds this is the single biggest thing holding B2 down. The cheapest test settles the risk the paper ranks first: one robot, two INMP441s and a piezo, recording at 0.5, 1 and 1.5 m with zero, one or two running N20s touching. That's about $30 and an afternoon (DESIGN.md already describes it under "Hearing next to running motors"). The 30 mm/s deaf threshold and the 1.5 s listening window are the parameters the cycle is most sensitive to. With no pauses, success is 1/20 at N = 20 (Table 7). They need a measurement behind them.
3. **[major] Contact pairing is free, instant and unbudgeted.** The sim pairs at contact onset in zero time with no radio traffic (`:383–386`). I instrumented a default N = 20 run (seed 22, 300 s, `onsets.mjs`): **0.96 contact onsets per robot per second**. That is as many pairing events as the robot sends gossip frames at 1 Hz. Swarm-wide it's about 19 events/s at N = 20 and about 50/s at N = 50. A scheme that matches on onset timestamps alone will see several unrelated onsets inside any ±20 ms window, so it has to match on the compass bearing (opposite sectors) as well. None of this is in the design, and its traffic isn't in the 11 B/s figure. DESIGN.md still describes the radio scheme only as "I felt contact on sector k at time t". My question from last round is still open: how is a 60 s contact re-confirmed after a dropped frame?
4. **[major] The compass is the most fragile sensor, and it's modelled as the friendliest.** The sim gives each robot one fixed bias plus drift (`yb`, `:373`). Indoors, the magnetic field varies with position: rebar, steel table legs, cable trays. And on this robot the BNO085 sits about 6 cm above four N20s, which carry permanent magnets and magnetic-encoder discs, with current changing under PWM. That's from general practice; I didn't measure it. The robot holds a fixed yaw on that compass, so its touch sectors and every map bearing inherit the error as it moves around the room. `RESPONSE.md` S1 says the spatially correlated disturbance is "Not done". 30° static bias already costs 6–8 points (Table 7). A field map of the actual arena floor, taken with one BNO085 on a cart, would tell you whether this is fine or a showstopper.
5. **[minor] The airtime figure is payload only.** `m.bytes += 7+3*links` (`:212`) has no frame header or PHY preamble. Each ESP-NOW frame carries a few tens of bytes of 802.11 overhead plus a preamble (from memory), so on air the swarm uses several times the "5 kbit/s for 50 robots". At ≤ 1 frame/s per robot that's still only a few percent of one channel, so the conclusion holds. But a firmware engineer will budget frames per second, not bytes. State it that way.
6. **[minor] The diagrams are still from v1, with the wrong mux pins.** DESIGN.md says so itself (`:13`, Wiring caption), and paper Fig. 6 reuses them. This has been flagged for three rounds, and it takes about an hour of redrawing.
7. **[minor] Stale cross-references.** DESIGN.md says the pairing-error sweep is "Fig. 4 of the paper", but it's Fig. 3 in the compiled PDF. DESIGN.md's gossip paragraph counts "6 + 3 bytes per link", while broadcast counts 7 + 3 (`:212`).
8. **[minor] The paper still says "hardware-honest channels"** (`slugbot.tex:71`, `:100`), while Sec. 9 and the Table 7 caption say "hardware-motivated" and "best guesses … not measurements". Use the second phrase everywhere until something is measured.
9. **[minor] Assembly still won't scale.** Hand-wired protoboard, no carrier PCB (DESIGN.md "Wiring (no custom PCB)"). Fine for 3 robots, a soldering marathon for 20.

### Requests for the next version

1. A **"realistic hardware" row** in Table 7 combining broadcast 1 Hz / 8 s, `deafnb`, 15° compass bias, 5% pairing error and a short noisy lamp, at N = 20 and 50 with 20 seeds. Also run the touch-only arm under the same stresses, so the main comparison is shown under build conditions.
2. **One bench sheet with any real number.** The mic-next-to-motors test comes first. Then the Velostat force curve on one sector, and the braked-mecanum push test.
3. **A specified pairing protocol** (onset timestamp + compass bearing + sector), with its message cost added to the airtime figure. Simulate its failure modes: two onsets in the same window, and re-pairing after loss.
4. **A spatially varying compass field** in the sim, even a smooth random field of 10–20°, plus a field-survey bench task.
5. Redraw both hardware diagrams. Fix the Fig. 4 reference and "hardware-honest".

### Questions for the authors

1. Under combined stress at N = 20, does own-map steering still beat touch-only on paired seeds?
2. What exactly does a robot transmit at contact onset? How does the partner disambiguate when two contacts start within the same 20 ms?
3. Where on the robot does the BNO085 go relative to the N20 magnets, and has anyone looked at its heading error while the motors run?
4. Is 1.5 s of listening enough once room echo is included? The sim hears only the nearest click, with flat 10° bearing noise.

### Will it fly?

| Component | Verdict | Why |
|---|---|---|
| Chassis, N20s, mecanum, DRV8833 | Yes | 4.7× speed headroom. Robots drive about 35% of the time, with about 7.5 motor starts per minute (my instrumented run), which is easy on N20s. Mecanum rollers will wear on a sealed floor; budget spare wheels. Pushability is unmeasured. |
| Velostat ring | Probably | Baseline tracking plus hysteresis is the right plan. The microswitch fallback ($3.20) is in the BOM. |
| Power | Yes | A cycle culminates in about 2–3 min against a ~50–80 min pack estimate. Protection board required. One charger per 3–4 robots is correctly planned. |
| ESP-NOW broadcast | **Yes** (up from last round) | ≤ 1 frame/s per robot, so a few percent of airtime at N = 50. Equivalent to the default at N = 50 (Table 7). |
| Contact pairing | Risky | It costs nothing in the sim, but on the robot it's about 1 event/s per robot with no protocol (W3). Tolerance to errors is good (15% is equivalent at N = 50). |
| Mics + buzzer relay | Plausible, unmeasured | Stop-to-listen is modelled, and so is neighbour deafness. Everything depends on the 30 mm/s threshold. |
| BNO085 compass | **Doubtful indoors** | Motor magnets nearby and a spatially varying room field (W4), with no spatial model yet. |
| Phototransistor lamp | OK to about 3 m | At N = 50 the short noisy lamp costs 13 points, and it is the largest single piece of my combined loss. |
| Everything at once | **Not yet** | 2/20 successes at N = 50 under combined stress (W1). |
| Camera oracle | ≤ 10 robots | The 9 m² arena (DESIGN.md admits this). |
| Hand-wired boards | ≤ 5 robots | Needs a carrier PCB. |

**Bottom line.** A 3–10 robot camera-assisted demo of the touch rules (build steps 1–4) can be built today from this BOM, and I'd fund it. The decentralized cycle is buildable in parts. Each subsystem passes alone in sim, but together they lose most of the margin, and the two weakest links (pairing protocol and indoor compass) have no design yet.

### Where this could make money or make noise

1. **Museum or science-centre exhibit (best bet).** The robots starve, pulse orange, stream together, crawl to a light and burst into spores, a cycle of about 2–3 minutes. The exhibit could run under a camera oracle with a controlled lamp and no compass, so it would never need the fragile channels. Missing pieces: auto-docking chargers, kid-proof bumpers, a fixed-length "show mode", and r ≈ 50 mm robots so 20 fit on about 5 m².
2. **Swarm-robotics teaching kit.** The sandboxed `makeBrain()` plus a contract test is a great "write it in the browser, flash it to the robot" loop. Missing pieces: the C++ port with observation replay (AGENTS.md open question 8), a carrier PCB, and a $60–80 variant.
3. **Infrastructure-free cohesion for packed robots (long shot).** The mechanism result travels: remembered membership, not exact geometry, holds the body together (`oracleposc` 2/40 vs `oraclewin` 23/40). Warehouse tote-robots in a jam, or modular robots in rubble, are where line of sight and RF are poor. Missing piece: a task the collective wins, ideally pushing, which a lone robot physically can't do.

### Small additions with big payoff

1. **The combined-stress row** (W1). It's an afternoon of compute and the most important number for anyone deciding to build.
2. **A mic-next-to-motors recording** on the site. It's one plot, and it answers the paper's own first-ranked risk.
3. **A modulated IR beacon instead of the lamp** (38 kHz LEDs with TSOP-style receivers, from memory). It's robust to room light, the range becomes a spec, and it closes the lamp stress that dominates my combined loss.
4. **Drop the magnetometer for a shared optical heading reference** (for example, one IR beacon on the wall that each robot bearings off at boot and then holds with the gyro). The design doc already names this as the fallback. Make it the plan.
5. **A carrier PCB** for the DevKit, two DRV8833s, the mux, the expander and the buck.

*Commands run (about 6 min of compute):*
- Copied the repo to `/tmp/scratch2-builder/repo`.
- `node /tmp/scratch2-builder/one.mjs <N> <seed> combo|combo_nolamp` called `v4cycle` with `cond: 'default'` plus the overrides above. Seeds 11–220 step 11, N = 20 and 50, outputs in `combo.jsonl` and `nolamp.jsonl`. Deltas are paired against committed `cycle_robust.json` defaults, with a t-interval.
- Default reproductions: seeds 11 and 22 at N = 20.
- `onsets.mjs` counted contact onsets and drive time in one default N = 20 run.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 6 | Broadcast radio and neighbour deafness are now modelled well, but stresses are only tested singly (combined they cost about 20 points), pairing is free and instant, and the compass has no spatial error. |
| B2 | Path to a physical build | 5 | BOM and DESIGN.md are coherent and costed, but there is still zero bench data, no pairing protocol, v1 diagrams and no carrier PCB. |

---

## 5. The Naturalist (Subject-matter expert (Dictyostelium biologist))

*Checks fidelity to the real slime mold and suggests biology worth borrowing.*

**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Major revision · **Confidence:** 4 / 5 (high on the organism; I checked the robotics only where it touches the biology)

### Summary
*Bare `:NNN` references are lines of `sims/v4-relay-cycle.html`; paper lines are given as `slugbot.tex:NNN`.*

The swarm feeds, starves, relays click pulses as an excitable medium, streams into mounds, migrates as one or more slugs toward a lamp, culminates, and splits into a front "stalk" and dispersing "spores". This round the authors did what I asked for most: they committed the refractory ablation (`tab_mech`: refractory 0 s costs −24.3 points, CI −31.9 to −16.8, 20:2 discordant pairs; the first slug forms at about 180 s instead of 90 s). They added a food-on arm, the Table 3 rows I requested (fastest pacemaker, tip leads, fates in the mound, stalk death), and, most pleasing to me, they built my Borrow #1: a dim lamp with no bearing, where each slug robot fits a plane to the light levels gossiped across its map. The fit is functional (52% vs 25% culminated, paired −26.3, CI −38.6 to −14.1). The honest result that a lone run-and-tumble robot still does better (81%) is reported in the abstract. As biology-for-function this is now a real paper.

What still falls short: the "stalk" share in Table 3 and Sec. 5 is a parameter, not what happens. My probe finds that about 8% of dispersing robots become stalk, and 5 of 13 runs make no stalk at all. The food arm barely exercises feeding. One limitations sentence now contradicts the new results. And a few biological characterizations are still loose.

### Strengths
- **The refractory period now has a measured job.** It is in `tab_mech`, it was pre-registered (`PREREG_iter02.md:13`), and the paper cites it where it claims waves "cannot travel back" (`slugbot.tex:171`). The committed −24.3 points agree with my probe last round (−20 to −25). This is the most organism-faithful control in the paper: in *Dictyostelium*, the refractory period is what makes cAMP waves propagate outward rather than reverberate (Tomchik and Devreotes, cited).
- **Collective gradient sensing was tried, and tried fairly.** The plane fit (`:166–170`) uses only gossiped light levels at map positions, the offsets drift like real uncalibrated photodiodes, the predictions were registered first, and the failed one (H2b) is reported as failed. The ablation "same maps, no fit" is the right single-variable control. A biologist reading `tab_dim` learns something true: pooling readings across a body helps that body, but the benefit can be smaller than the cost of forming the body.
- **Table 3 is now an honest ledger.** Ten of sixteen rows say "no" or "partly" for v3 (`slugbot.tex:200–215`), including the two I pressed hardest on: "Tip leads and steers the slug → every robot steers on its own map; no robot leads" and "Fates set in the mound → no". It is rare to see an inspired-by paper list its own departures this plainly.
- **Stop-and-listen is still the nicest accidental fidelity.** Hearing while driving would add 12–18 points; removing the listening pauses costs 11–30 (`tab_robust`). Aggregating amoebae also move in steps, a burst of directed motion with each passing wave and little in between (from memory, the classic time-lapse work of the 1970s). The robots arrived at this for a hardware reason, and it works.
- **Several slugs are now described as normal** ("The swarm does not move as one body", `slugbot.tex:311`), which matches a real field of amoebae splitting into many aggregation territories.

### Weaknesses
1. **[major] The realized stalk fraction is not the 20% the paper states, and is sometimes zero (N1).** The role is chosen once, on entering stage 4, by each robot counting how many robots in its *own* map lie ahead of it along its *own* head direction (`:145–150`), and only if its map has at least `nmin` = 8 robots. Nothing makes those private judgements add up to a fifth of the body. I measured it (scratch `/tmp/scratch2-naturalist/probe.mjs`, default condition, 600 s, roles recorded on stage-4 entry):

   | N | seeds | dispersing robots | stalk | stalk share | runs with no stalk |
   | --- | --- | --- | --- | --- | --- |
   | 20 | 1–4 | 40 | 2 | 5% | 3 of 4 |
   | 35 | 4–6 | 52 | 2 | 4% | 1 of 3 |
   | 50 | 1–3 | 65 | 5 | 8% | 1 of 3 |
   | 80 | 1–3 | 129 | 14 | 11% | 0 of 3 |
   | all | 13 runs | 286 | 23 | **8%** | **5 of 13** |

   These are small samples on seeds of my choosing, not the committed seeds. Even so, "the front 20% stay" (`slugbot.tex:190`, Table 3 row at `:214`, `AGENTS.md:61`) describes the parameter, not the outcome. My guess, which I did not test: at the lamp, robots on different sides of the lit disc have head directions that point in different directions, so "front" is not one shared direction. In the organism the prestalk share is about 20–25% and is actively regulated (from memory). S7 asked for the realized fraction last round, and the response says it was not done.
2. **[major] The food arm hardly runs the feeding stage, so "feeding is now part of a reported number" overstates it (N2).** `food: { food0: 3 }` (`jobs.mjs:146`) gives three patches of 40 robot-seconds each (`:368`), with regrowth off (`jobs.mjs:152`). In my probe (N = 50, seeds 1–3), 12–14 of 50 robots ever ate, and all food was gone by 16–24 s. The first pacemaker appears at 31.1 s on average in the food arm, against 30.7 s in the default (`cycle_mech.json`), because the robots that never found food starve on the usual schedule. "Changes nothing (+0.8)" (`slugbot.tex:317`) is true, but it shows the cycle tolerates a brief meal. It does not test starvation as the trigger. A real test would set food so that most robots feed for several hunger thresholds and the field runs out unevenly. Then ask whether aggregation starts in the starved region first, which is what happens on a real lawn of bacteria.
3. **[minor] A stale limitations sentence now contradicts the results.** `slugbot.tex:402`: "All outcome runs start from a starving swarm, so the feeding stage is not part of any reported number". The response (M5) says the opposite, and `tab_mech` has the "Start with food" row. One of the two must change. Given W2, I would keep a softened version of the limitation.
4. **[minor] "First-pacemaker-wins" is attributed to the organism.** `slugbot.tex:79` says the relay "borrows the threshold, the refractory period and the first-pacemaker-wins logic" from Tomchik and Devreotes and Gregor et al. The organism does not work by first-wins. Centres compete by frequency, and Gregor et al. describe a density-dependent onset of collective firing (cited). Table 3 already says "Fastest pacemaker wins → no". Reword line 79 to say the first-wins rule is the authors' simplification.
5. **[minor] Wording carried over from last round.** "Phototaxis away from food" (`:211`) is still muddled: slugs migrate toward light (and heat), and leaving the feeding area is a consequence. The appendix still gives the 25 s hunger threshold (`:451`) with no note that it is about four relay periods, where competence in the organism takes hours of starvation and many periods. Both are one-line fixes.
6. **[minor] The dim-lamp gradient is not shallow enough for the comparison to favour the body.** One quantization level spans 9–14 r (`slugbot.tex:355`), about one slug diameter. A lone robot at 1.6 r/s crosses a level in under 10 s, and the 20 s offset drift (`ltau`) changes little within a 3 s run, so temporal comparison works for it. The body, meanwhile, fits a plane across roughly one level. The test was registered and reported honestly, and I do not fault the result. But it was not the regime where the organism's trick pays off (W6 → Borrow #1 below).
7. **[minor] Stalk and spores never do anything that is measured.** Apart from "culminated", no endpoint depends on the stalk/spore split, the 20 s stalk time or the 12 r spread. They remain decorative for N2. That is acceptable for a perspective if the paper says so; at present it does not.

### Requests for the next version
1. Report the realized stalk share per body (mean, spread, share of runs with zero) from `cycle_outcomes`, and fix the text and Table 3 row to match. Better still, gossip role counts and regulate (Borrow #3).
2. Fix `slugbot.tex:402` and reword `:79`, `:211` and the hunger-threshold row (W3–W5).
3. Make the food arm a real feeding test: enough food that most robots eat for several hunger thresholds, patches that run out at different times, and a report of where and when the first pacemaker appears relative to the last food.
4. Run the dim lamp along a gradient-steepness axis (levels per 10 r), slug vs lone robot, so the crossover, if there is one, is located rather than guessed.

### Questions for the authors
1. Can you confirm the realized stalk fraction from your own seeds, and is my head-direction explanation right?
2. In the refractory-0 runs, do waves reverberate (robots re-fire on the back of their neighbours' pulses), or do robots mainly lose their bearing? A pulse-count trace per robot would tell.
3. Of the roughly one third of robots that never join, how many never heard a pulse at all?

### What *Dictyostelium* actually does
| Real mechanism | What the work does | Accurate? | Missing |
| --- | --- | --- | --- |
| Starvation (hours) makes cells competent | Hunger 25 s → competent (`:223`) | Yes, time compressed | A food arm that actually tests it (W2) |
| Fed cells return to growth | Stage 1 robot that senses food reverts (`:227`) | Yes | — |
| Density-gated onset of collective firing (Gregor 2010); conditioned-medium factor needed for signalling (from memory) | Any lone competent robot fires after 12–36 s | No | Quorum gate (Borrow #4) |
| cAMP relay, delay and refractory period, outward waves | 0.3 s delay, 4 s refractory | Yes | **Now ablated**: −24 pts without it |
| Adaptation: cells ignore the back of the wave | Bearing only from the accepted pulse | Yes | — |
| Faster centres capture territory | Fixed 6 s period; first wins | No (named in Table 3; line 79 contradicts) | Frequency competition |
| Stepwise movement with each wave | Move 4 s, then listen | Yes in pattern, different cause | — |
| Many territories, many fruiting bodies | 1–4 slugs per run | Yes | Per-body arrival metric |
| Fates biased early (nutritional state, cell-cycle phase), set in mound; prestalk sorts to tip (from memory) | Role chosen at culmination by own-map position | No, named | Early fate (Borrow #3) |
| Prestalk ≈ 20–25%, regulated (from memory) | 20% parameter; **realized ≈ 8%, zero in 5/13 runs** | No, misreported | Report and regulate (W1) |
| Tip signals and leads the slug | Signalling stops; every robot steers itself | No, named | — |
| Slug narrow at tip; cells throughout crawl | Wide head; interior brakes | No, named | — |
| Phototaxis and thermotaxis of the whole slug, sensitive to very shallow gradients (from memory) | Per-robot lamp bearing; dim lamp: plane fit across map | Partly (dim lamp is a fair analogue) | The lens mechanism (Borrow #2) |
| Overhead light, low humidity, ammonia loss → culminate (from memory) | 20% of map lit → culminate | Partly, fair | — |
| Stalk cells die to lift spores | Front robots hold 20 s, then lie dormant | No, named | — |
| Spores germinate on food | Dormant until food sensed | Yes | Never exercised (regrow off) |

### Borrow these next
Ranked by how much each could help the paper's main open problem: a task the collective must win.

1. **Reach the regime where the slug really out-senses a cell.** Slugs follow temperature gradients far shallower than a single cell should resolve; the figure usually quoted is a few hundredths of a degree per centimetre (from memory, the thermotaxis work of the 1970s–80s). The body's edge is a long *spatial* baseline, and the slug moves too slowly for individual cells to compare over time. The robotic translation: make temporal comparison expensive for a lone robot rather than merely noisy. Use a gradient of well under one level per slug diameter. Give each robot a sensor offset that drifts on the robot's own travel time scale (`ltau` ≈ the time to cross a level), and add dither so the body's many quantized readings average below one level. Sweep steepness, as in Request 4.
2. **The slug as a lens: steer by differential thrust, not by fitting.** A real slug needs no compass bearing to the light. Its translucent body focuses light onto the far side, the cells there are stimulated more, and the slug turns toward the light (from memory, the Francis/Poff lens experiments). The robot analogue is a body-scale Braitenberg vehicle. Each edge robot scales its crawl speed by its own *local* light level, inverted so that the dimmer flank pushes harder and the body yaws toward the bright side. No plane fit, no map geometry, and only intensity is gossiped. It is cheap to add as an arm next to `dim`, and it tests whether the body can *be* the sensor rather than *compute* the sensor.
3. **Prestalk at the front, chosen early and regulated by gossip.** Assign roles at slug onset, not culmination. Gossip each robot's role in its entry, so a robot can see the prestalk share in its map. Convert frontmost prespore robots when that share is below 20%, and the rearmost prestalk when above, as cut slugs restore proportions (from memory). Then let prestalk robots keep clicking during migration. That fixes W1, and it gives the stalk a job: recruiting the third of the swarm that never joins.
4. **A quorum before anyone may become a pacemaker.** Starving amoebae secrete a density factor and only signal once enough neighbours are present (conditioned-medium factor; Gregor's dynamic quorum is already cited). Let a robot fire spontaneously only after it has heard or touched *k* distinct starving robots within a window. Prediction: fewer isolated centres, fewer and larger slugs at N = 80 (currently 3.9 slugs, first body 14%).
5. **Lift the spores: a goal one robot cannot reach.** The organism's own reason for being collective is the fruiting body: cells that die so that spores sit high enough to be carried away. The literal analogue is a site that "counts" only while *k* robots hold it at once, or a payload that needs several robots to push. Such a site is a fairer benchmark for a slug than a lamp every robot can see. It is the honest version of open question 6.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Stages run in the organism's order and Table 3 names nearly every departure, but the stated 20% stalk share is really about 8% (zero in 5/13 probe runs) and line 79 credits the organism with first-pacemaker-wins. |
| N2 | Biology used for function | 6 | The relay, refractory period, stop-to-listen and body-level gradient fit now each have paired controls, but the food arm barely feeds, the stalk/spore split drives no endpoint, and the borrowed collective strategy still loses to a lone robot. |

---

## 6. The Postdoc (Meta-reviewer)

*Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal.*

**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

### The short version

The recommendations are the same as last round: one Reject (Reviewer 2), three Major (Advisor, Builder, Naturalist) and one Minor (Champion). This time the authors did the experiments the plan asked for, pre-registered them, and reported the ones that went against them. Every number I recomputed matches. The pipeline now meets last round's M7 done-criterion exactly. I deleted `numbers.tex`, ran `node experiments/record.mjs` and then `python3 experiments/plot.py`, and both `paper/generated/` and `paper/figures/` came out byte-identical (`diff` empty). The contract test prints "all contract checks passed" (45 s), and `test_determinism.mjs` passes.

I checked every reviewer probe against its committed rows and reran one row of each. All of them hold. Three findings change the plan:

1. **The dim-lamp "collective sensing" result has a control that cannot fail** (Advisor W1). In `dimnofit`, slug steering is `g0=m.light||(P.gfit&&m.grad)||m.hd||m.rh` (`v4-relay-cycle.html:264`). `m.light` is null in dim mode (`:204`), and `m.hd` starts as null (`:136`) and is never reset, so the slug steers on the random `m.rh` drawn at slug onset (`:144`). H2a therefore compares using light with ignoring it. It does not compare pooled sensing with individual sensing.
2. **"The cycle runs at 1 Hz broadcast" holds at one size out of three.** Reviewer 2's N = 80 probe gives −14.0 points (t-CI −25.6 to −2.4), with 9 of 10 pairs worse. At N = 20 equivalence is not shown. The abstract (`slugbot.tex:52`) does not hedge.
3. **The headline survives combined hardware stress, which is better news than the Builder concluded.** I ran touch-only steering under the Builder's combined stress, on the same 20 seeds. Own maps still win by +16.2 ± 12.0 points at N = 20 and +18.5 ± 5.3 at N = 50, in 10–2 and 19–1 pairs.

The paper is a sound, honestly bounded mechanism study in a life-cycle title. ANTS/DARS still needs a task the collective wins and results at buildable settings; a Frontiers perspective is a text pass away.

### Where the reviewers agree

- **Maps against touch-only steering is real.** Culminated share is 59% vs 25%, paired −33.8 (t-CI −40.4 to −27.2), 28:0 discordant pairs (Advisor, Champion, R2). I recomputed this.
- **The lone robot wins both lamps, and the paper says so** (all five). `photo` is +30.8 (t-CI +25.6 to +35.9), with 40/40 pairs higher. `dimphoto` is +29.1.
- **Membership that outlasts contact is the best mechanism result**, but the wording overreaches. "A second or more" (`:417`) is contradicted by `ttl1`: −6.2, CI −11.5 to −0.9 (Advisor W3, Champion W6).
- **The text has gone stale in places.** The feeding sentence at `:402` (Advisor W8, Champion W4, Naturalist W3). The "Runaway breakaways" lesson at `:159`, set against `posc` (Champion W2, R2 W3). "Built only from contact" at `:63` and `:417` (R2 W5).
- **The tuning and development-seed confound is open** (Advisor W5, R2 W3, Champion W3). `grep -in tun` finds nothing in RESPONSE, the paper or AGENTS.
- **There is still no bench data** (Builder W2; Advisor red pen; RESPONSE S5 "Not done").

### Where they disagree, and who's right

1. **Reject, Major or Minor?** Major. R2's probes are all correct, but they show that the paper lacks a *function*, and the paper already concedes that in its abstract. They refute no stated comparative result. The Champion's Minor rests partly on H2a being "genuine collective sensing", and that does not survive item 2.

2. **Is H2a collective sensing?** The Champion (S3) and Naturalist ("the right single-variable control") say yes. The Advisor says it is not shown. **The Advisor is right**: see the code trace above. The `dimnofit` slug steers on a random heading. Its slugs still reach the lamp front in 13/20 runs, but succeed in only 5/20. The fit beats having no light information. Whether pooling beats each robot's own temporal gradient inside the slug is untested.

3. **Do combined stresses erase the map's advantage?** The Builder's combined rows reproduce exactly (`combo` N = 20 seed 11: culminated 0.65; N = 50 seed 22: 0.42). Their deltas match: −18.8 ± 15.3 and −20.0 ± 7.9. But the Builder's inference that "at N = 20, the map's advantage over touch alone is roughly gone" compared stressed maps with *unstressed* touch-only. Paired and both stressed, the advantage holds at both N (my numbers above). **The Builder's measurement is right and the inference is wrong.**

4. **Why do own maps beat the exact-position oracle by about 5 points?** The Advisor and R2 say tuning. The Champion says development seeds. The Champion's seed split reproduces: across the 13 arms, the mean Δ is −5.9 on seeds 11–110 against −0.1 on 121–220. The default itself is luckier on the original seeds (0.56 vs 0.47 at N = 20). The fresh-seed `oraclepos` reproduces too: −1.6 ± 7.7, n = 20, and seed 132 reran exactly.

   On the original seeds *at the same two N*, however, `oraclepos` is −4.4 ± 6.8. Neither interval excludes zero, so the probe cannot separate the two explanations. Neither side is shown right. Plan item M5 tests both.

5. **What does `posc` isolate?** The Champion says membership. The Advisor says membership plus COM jitter. R2 says a leash on a controller fitted to stale members. The code (`:421`) keeps the count `K` but averages the COM over the touching subset, so the Advisor's confound is real. All three readings fit the data. M6 separates them.

6. **Is the radio settled?** The Builder is right about payload (combined runs use 10–11.5 B/s at N = 50). R2 is right about scope (N = 80). The abstract is not.

### Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes; determinism passes | A, R2 | Confirmed | Writable copy: "all contract checks passed" (44.7 s); determinism PASS (23.8 s) |
| `plot.py` regenerates `paper/generated/` exactly | A | Confirmed, and stronger | Normal run: identical. Clean run (delete `numbers.tex`, `record.mjs`, `plot.py`): `numbers.tex` and all figures identical. `build_site.py` reproduces `site/index.html` |
| `dimnofit` steers on a random heading | A | Confirmed | `v4-relay-cycle.html:136,144,204,264-265` |
| `\robSeeds` = 10 printed for a 20-seed table | A | Confirmed | `plot.py:618` computes it in `tab_dim()`; `numbers.tex:386`; `pdftotext`: "Table 9 reruns the cycle … with 10 seeds" |
| ttl1 −6.2, ttl8 −7.7, both CIs exclude 0; ttl1 = ttl2 = 22/40 | A, R2 | Confirmed | Recomputed from `cycle_mech.json` |
| Airtime is a 600-s mean | A | Confirmed, partly | `jobs.mjs:193` divides by `T`. But 318 B/s for the default is the same window, so "11 vs 318" is like for like. Only the "several Mbit/s" sentence (`:269`) mixes windows |
| CIs fall back to z beyond n = 10 | A | Confirmed | `plot.py:8,33` |
| Short-lamp `photo` +14.0, 7/10 vs 3/10, 9 of 10 pairs | R2 | Confirmed | `probe_rows.json`; t-CI +2.2 to +25.8 (bootstrap 4.2 to 23.2). The `lampnoisy` rerun equals the committed rows |
| `bcast` N = 80: −14.0, 2/10 vs 6/10 | R2 | Confirmed | t-CI −25.6 to −2.4 |
| At 3 r, own maps 2/40 vs photo 16/40 | R2 | Confirmed | `tab_thresh.tex` |
| No occlusion; turning in place does not deafen | R2 | Confirmed | No `occlu` in the sim; `u.v` adds 0.01·\|ω\| (`:434`) vs `deaf` 0.3 |
| Modular-robot and aggregate-programming neighbours uncited | R2 | Confirmed | No Funiak, Beal, Bachrach, Turgut, Olfati or Bjerknes in `refs.bib`; Gilpin appears only on M-Blocks |
| Frame sizes 41–71 B (max 301 B) | R2 | Not checked | No output was saved |
| AI listed as author | R2 | Confirmed as fact | `slugbot.tex:35`. The venue policy is from memory and unverified |
| `posc` 2/40, `win` 23/40, `posf` = `pos` (−1.5 ± 4.6) | C, A | Confirmed | Recomputed |
| Seed split −5.9 vs −0.1; fresh `oraclepos` −1.6 | C | Confirmed, weaker than presented | Matched-N comparator −4.4 ± 6.8 (see above) |
| Combined stress −18.8 / −20.0; 5/20 and 2/20 | B | Confirmed | Recomputed; two rows reran exactly |
| "Map advantage roughly gone at N = 20" | B | **Refuted** | My paired, stressed touch-only arm (40 runs, 3 min 14 s): +16.2 ± 12.0 / +18.5 ± 5.3 |
| 0.96 contact onsets per robot per second | B | Not checked | — |
| Realized stalk share about 8%, often zero | N | Confirmed on committed seeds | Naturalist's `probe.mjs` with seeds 11–88: N = 20 gives 4/90 (4%), zero in 5/8 runs; N = 50 gives 10/100 (10%), zero in 0/4. Dispersal counts match committed `culminatedFrac` |
| Food arm barely feeds | N | Confirmed | First pacemaker 31.1 s vs 30.7 s |
| `:79` first-pacemaker-wins credited to the organism | N | Confirmed | `slugbot.tex:79` vs Table 3 |

### Does the response hold up

- **M1. Holds.** `photo` is committed at 4 N. The dim lamp was pre-registered, and H2b's failure is reported. But H2a's control is weak (see above).
- **M2. Overstated.** "Done" holds at N = 50. N = 20 is not shown, N = 80 fails (R2), and the abstract does not hedge.
- **M3. Mostly holds.** Left: "built only from contact" (`:63`, `:417`, title), "no map" row labels, `:93` framing, "hardware-honest" (`:71`), `\robSeeds`.
- **M4. Holds numerically.** "A second of memory is enough" is contradicted by `ttl1`. The matched-timeout oracle was not done.
- **M5. Refractory holds** (−24.3, 20:2). Food is reported, but it does not test starvation, and `:402` contradicts it.
- **M6. Partly.** Five references were added. The DOIs cannot be checked offline. Modular-robot and aggregate-programming neighbours are missing.
- **M7. Holds exactly** (my clean run).
- **S1, S2, S6 hold; S3 partial; S4 partial** (TOST 11/32 confirmed; no Holm or CMH); **S5 not done.**
- **S7. Partial.** The realized stalk share was not reported, and it is 4–10%.
- **Pre-registration:**
  - H1 holds. H2a holds but cannot fail. H2b failed and was reported.
  - H3: the outcome is split (equivalent at N = 50, not shown at N = 20). The abstract picks the favourable branch.
  - H4: holds on culminated share. On success, ttl1 = ttl2. The ttl8 loss was unpredicted and is not flagged.
  - H5 holds.
  - H6 is applied in Table 7 but not at `:374` ("a few points at most").
  - Commit 026b998 cannot be checked: the snapshot has no `.git`.

### What to ignore (for now)

- PHY-level 802.11 modelling; state frames per second (Builder W5).
- Museum, kit, PCB, IR-beacon and optical-heading routes (Builder).
- Naturalist Borrows 3–4 as mechanisms; report the stalk share now, regulate later.
- 30-seed robustness rows; 20 seeds with TOST is adequate.
- The video and GIFs.

### The revision plan

#### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | **Text truth pass.** (a) Compute `\robSeeds` in `tab_robust()` and assert macro = row denominators. (b) Delete or soften `:402`. (c) Change `:417` to "about 4 s; 1 s and 8 s each cost 6–8 points (CIs exclude 0)". (d) Abstract and conclusion: "1 Hz broadcast is within 10 points at N = 50, not shown at N = 20, and loses at N = 80". (e) Remove "built only from contact" (title, `:63`, `:417`). (f) Fix `:79`, `:93`, `:159` (reconcile with `posc`) and the "no map" labels. (g) Change "hardware-honest" to "hardware-motivated". (h) Replace "The body senses collectively" (`:357`, contribution 3) with "the slug uses pooled readings". (i) Report the realized stalk share (mean, share of runs with zero) from a committed script instead of "front 20%" (`:190`, Table 3, `AGENTS.md:61`). (j) Fix `CITATION.cff` (it still says v2). | S (1 day) | A1, C2, N1, P1 | `grep -n "only from contact\|second or more\|not part of any reported\|senses collectively\|hardware-honest" paper/slugbot.tex` is empty; the `make check` assertion passes |
| M2 | **Dim-lamp controls that can fail, plus a steepness axis.** Pre-register first. Arms: `dimind` (inside the slug, each robot steers on its own temporal gradient; maps unchanged) and `dimperm` (plane fit on light levels permuted across map members). Sweep gradient steepness (3 levels, with `ltau` matched to the time to cross one level, Naturalist Borrow 1) for `dim` vs `dimind` vs `dimphoto`. N = 20 and 50, 20 seeds | M (about 1 h compute) | A2, C1, N2, R1 | `tab_dim` has `dimind` and `dimperm` rows, and the collective-sensing sentence cites `dim − dimind` with a paired CI, or is withdrawn |
| M3 | **Headline at buildable settings.** (a) `bcast` at N = 20, 35, 50 and 80, 20 seeds. (b) A "realistic hardware" row (the Builder's combo) for own maps *and* touch-only at N = 20 and 50. Commit the Builder's combo script and my nomap rows. (c) `nomap`, `oraclepos`, `oracleposc` and `oraclewin` under `bcast` at N = 50 | M (about 2 h) | R1, B1, A1 | Table 7 has the combo rows paired with touch-only; the abstract's radio sentence quotes the 4-N result |
| M4 | **A task one robot cannot solve, chosen before running it.** Add light occlusion by robots (a real channel fix in its own right, R2 W6). Then pre-register either an occluded lamp or a site that counts only while k ≥ 3 robots hold it (Naturalist Borrow 5). Compare against a *fully* lone `photo` (no map-based onset or culmination) and a BEECLUST arm. N = 50 and 80, 20 seeds | L | R1, C1, R2, N2 | A paired CI for own maps vs the best lone baseline is reported either way, and the abstract states the outcome |
| M5 | **Tuning and seed confound.** State in the Methods how the Eq. 1–2 constants, T and the refractory period were chosen, and on which seeds. Rerun `default`, `oraclepos`, `oraclewin` and `nomap` on seeds 121–220 at all 4 N (160 runs), and declare 121–220 held out | S–M (about 40 min) | A2, R1, C1 | Open question 3 is answered or labelled a possible tuning artifact; `tab_mech`'s key rows exist on held-out seeds |
| M6 | **Membership vs smoothing.** Add `oraclelp` (touching component, no memory, COM low-pass filtered with τ = 4 s) and a matched-timeout membership oracle | S–M | A2, R2 W3, C1 | The mechanism sentence names which of membership, smoothing or leash survives |
| M7 | **Positioning.** Contact-only modular-robot localization, Pebbles/Miche, aggregate programming/field calculus, Turgut et al. heading sharing, consensus centroid estimation, and Bjerknes et al. emergent taxis, each found via a library search, not from memory. State the delta | S–M | R2 | Each is cited with a checked DOI; "What is new" names the delta |

#### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | One bench measurement. B2 cannot rise without it. The $30 mic-next-to-motors test (Builder W2) | M | B2 | Any measured number in DESIGN.md |
| S2 | Pairing protocol spec (onset + bearing + sector), with its traffic in the airtime figure. Plus a spatially smooth compass field (10–20°) in the sim | M | B1, B2 | DESIGN.md section and one Table 7 row |
| S3 | Statistics: t-quantiles for every n; Holm across the paper's comparisons; CMH or a stratified estimate by N; a pre-registration scorecard table (H, test, result, verdict) | S | A2 | Table in the paper |
| S4 | Restructure (Champion fixes 1–3): lead with maps vs touch vs oracles, a mechanism figure, and a forest plot of paired Δ; v1 material to an appendix | M | C2, C1 | The first results figure is the forest plot |
| S5 | A real feeding test (enough food for several hunger thresholds, patches running out unevenly; report where the first pacemaker appears) | S–M | N2 | One Table 4 row and one sentence |
| S6 | Slug-phase and peak airtime for `bcast` at N = 50 | S | A1, B1 | `:269` uses one window |

#### Nice

- **N1.** Pre-register an N = 200 `photo` vs own maps prediction (the trend runs 44.5 → 19.5). Effort S–M.
- **N2.** Lens / differential-thrust arm (Naturalist Borrow 2). Effort S.
- **N3.** Check the venue authorship policy for AI collaborators. Effort S.
- **N4.** Per-body arrival metric; wave trace at `refr` = 0. Effort S.

### Reframing the story

**One-sentence claim.** *"A body map gossiped only between touching robots, in a shared compass frame, holds a deforming robot collective together because it supplies membership that outlasts brief loss of contact, not because it is accurate: with it, 59% of a swarm completes a slime-mold life cycle against 25% with touch-only steering, an advantage that survives combined hardware stresses, while a lone robot still reaches the lamp better on every task we have tried."*

- **Lead with the mechanism.** The life cycle is the testbed. This is the Champion's framing, and it matches what the evidence supports.
- **Do not call H2a collective sensing until M2 lands.**
- **Frontiers perspective:** M1 plus S4 gets there.
- **ANTS/DARS:** needs M2–M5, and realistically a positive M4. If M4 is negative, the honest mechanism paper is still publishable at a workshop or as a perspective.

### Note to the author

The project reproduces to the last digit, even from a deleted `numbers.tex`. The weak spots are in the prose, and in controls that could only succeed.

Your `dimnofit` slug steers on a coin flip, so beating it shows only that light helps. Use the lone robot's rule inside the slug as the control, and you will learn whether pooling pays.

There is also good news you have not claimed: the map advantage survives all the Builder's stresses at once. Put that row in Table 7.

Then do the one experiment that decides the venue. Make occlusion real, pre-register a task one robot cannot finish, and report whatever it says.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| P1 | Verified soundness | 7 | Every headline number and probe reproduced exactly and no bug moves a headline number, but confirmed text contradictions remain (wrong seed count, 20% stalk vs 4–10% realized, the unhedged 1 Hz abstract claim, and a collective-sensing claim whose control cannot fail). |
| P2 | Reproducibility and hand-off | 8 | Tests pass, and a clean delete-and-regenerate reproduces `numbers.tex`, all figures and the site byte for byte. Missing: a macro-vs-table assertion (the `\robSeeds` bug), committed scripts for the reviewer probes, and an up-to-date `CITATION.cff`. |

### Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 7 | 7 | Every overstatement the Advisor cited is confirmed in `slugbot.tex`; the score is consistent with the evidence. |
| A2 | Statistical and experimental rigor | 6 | 6 | The non-failing `dimnofit` control, the `posc` confound and the z-fallback (`plot.py:33`) are all confirmed. |
| R1 | Robustness to hostile probing | 4 | 4 | The short-lamp and N = 80 `bcast` probes and the missing occlusion are confirmed; my combined-stress run supports the headline but refutes none of R2's reasons. |
| R2 | Novelty and positioning | 5 | 5 | The missing neighbours are confirmed absent from `refs.bib`. |
| C1 | Significance of the contribution | 7 | 6 | The score rests partly on dim-lamp "collective sensing" being true; its control steers on a random heading (`v4-relay-cycle.html:264`), so that part is not shown. |
| C2 | Clarity and narrative | 6 | 6 | The `:159` vs `posc` contradiction and the missing mechanism figure are confirmed. |
| B1 | Hardware realism of the model | 6 | 6 | The combined-stress loss, free pairing and the fixed-bias compass are confirmed; the refuted N = 20 inference concerns the claim, not the model's realism. |
| B2 | Path to a physical build | 5 | 5 | No bench data (RESPONSE S5); BOM sums confirmed ($121.31 / $164.07). |
| N1 | Mechanistic fidelity | 7 | 7 | The stalk-share probe reproduces on committed seeds (4% at N = 20, 10% at N = 50); `:79` confirmed. |
| N2 | Biology used for function | 6 | 6 | Refractory −24.3 confirmed; the food arm feeds too briefly to test starvation (first pacemaker 31.1 vs 30.7 s). |
| P1 | Verified soundness | 7 | 7 | See Rubric scores. |
| P2 | Reproducibility and hand-off | 8 | 8 | See Rubric scores. |
