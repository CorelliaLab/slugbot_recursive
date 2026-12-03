# The Advisor — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

## Summary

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

## Strengths

1. **Honest framing of the negative result.** The abstract says "neither benchmark needs the collective yet" (`slugbot.tex:52`). Limitations repeats it, and the contribution list calls it "An honest baseline" (`:69`). Keep this. It is rare, and it is what makes the rest credible.
2. **Single-variable mechanism ablations that could have failed.** `oracleposf` rules out freshness. I recomputed `oracleposf − oraclepos` paired: −1.5 ± 4.6 points over 40 runs. `oraclewin` against `oracle` (23/40 vs 3/40) is exactly the test I asked for.
3. **Pre-registration with a disclosed peek.** The four single-seed probes are declared (`PREREG_iter02.md:3`), and H2b is reported as failed. That is how it should be done.
4. **Equivalence testing.** Margins were fixed in advance, and "tolerated" now means a TOST pass (`plot.py:489`). The 11/32 count is reported, not hidden.
5. **Reproducibility.** Every number is a macro, and the tables regenerate exactly.

## Weaknesses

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

## Requests for the next version

1. The two dim-lamp controls in W1: individual temporal-gradient steering inside the slug, and a permuted-level fit. Pre-register both.
2. A filtered-COM touching-component oracle (W4).
3. Slug-phase and peak airtime for `bcast` (W6).
4. A pre-registration scorecard table: hypothesis, test, result, verdict.
5. Fix `\robSeeds`, the Limitations sentence, the `:93` framing and the conclusion's memory sentence. Add a `make check` that fails when a macro disagrees with its table denominators.
6. An N-stratified estimate for the headline contrasts: a CMH test, or a mixed model with N as a factor. Use t-quantiles for every n.

## Questions for the authors

1. How were the Eq. 1–2 constants chosen, and on which arm?
2. The photo advantage shrinks with N in every step (44 → 20 points). Will you pre-register an N = 200 prediction for photo against own maps? It is the cheapest test of whether the collective ever wins on this benchmark.
3. Why does an 8 s lifetime hurt? Is it spurious members (`spurious` share), or slower response to real departures?
4. In `dimnofit`, N=20 seed 22, a random-heading slug ends with its front 3.3 r from the lamp. How often does a random heading still satisfy the 5 r front criterion? Does this make the secondary endpoint close to definitional at small arenas?

## Red pen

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

## What would make me proud

- A dim-lamp result that survives its strongest control. Either the fit beats individual steering inside the slug, or you write plainly that the slug uses pooled readings but gains nothing from pooling. Both are publishable. Only the first is a collective-sensing claim.
- A mechanism paragraph that separates membership from smoothing with one more oracle. It would then predict the ttl non-monotonicity rather than merely report it.
- An N=200 pre-registered photo-vs-maps run. The trend you have is the most interesting thing in the tables, and you have not said a word about it.
- A conclusion where every clause can be traced to a table cell by a reader with `numbers.tex` open. You are perhaps four sentences away from that.

You have built the most reproducible project I have reviewed in this loop. Every row I reran matched to the last digit. Hold the prose to the same standard as the code.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 7 | Abstract is honest about the baseline, but the conclusion overstates memory ("a second or more"), collective sensing and the 1 Hz budget, and the text prints a wrong seed count. |
| A2 | Statistical and experimental rigor | 6 | Paired, pre-registered, TOST and single-variable oracles, but the dim-lamp "no fit" control cannot fail, `posc` confounds membership with COM jitter, the tuning confound is open, and CIs are z-based and pooled across heterogeneous N. |
