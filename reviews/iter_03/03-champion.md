# The Champion — Review of "Slugbot: Body Maps Gossiped Along Contacts Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

## Summary

Simulated disk robots run a *Dictyostelium*-style cycle: starvation, click relay, streaming, mound, slug, phototaxis, culmination, stalk and spores. Every decision sits behind a sensing contract that a test enforces. Each robot gossips its contact list, with compass bearings, only to robots it touches, and lays out a private map of "its" body. The paper asks what that map contributes.

What this iteration adds:
- held-out seeds 121–220;
- a smoothing-vs-membership oracle (`oraclelp`);
- dim-lamp controls that can fail (`dimind`, `dimperm`) and a gradient-steepness axis;
- broadcast radio at all four N, an "everything at once" stress row, and the mechanism contrasts re-run under broadcast;
- realized stalk share and a pre-registration scorecard (Table `tab:prereg`).

I checked the response against the repository and ran one new control (below). Most of the response holds. The weak spots are a few stale sentences and the structure, which still buries the best result.

## Strengths

1. **A crisp oracle ladder.** At N = 20–80 with 40 paired runs per arm (`paper/generated/tab_mech.tex`, `tab_cycle.tex`):
   - own maps: 59% culminated, 29/40 succeed;
   - exact positions of the same members: 54%;
   - exact positions of members still in contact: 31%, 2/40 (McNemar 27:0);
   - true touching body with no memory: 29%;
   - touch-only steering: 25%.

   Every arm that sees only *current* contact collapses to the touch-only floor. Every arm with some temporal persistence recovers. This is a clean, single-variable result.
2. **The held-out seeds strengthen the core claim and kill a fragile one.** On seeds 121–220 (`tab_held.tex`), own maps beat touch-only by −32.7 (CI −38.3 to −27.1), almost exactly the original −33.8. The 5-point lead of own maps over the oracle disappears (−0.7). The authors pre-registered this (`experiments/PREREG_iter03.md:7`) and report the deflation openly.
3. **The dim-lamp controls can fail, and the claim survives them** (`tab_dim.tex`). Plane fit: 52%. Per-robot temporal gradient with the same maps: 29%, paired −22.6 (CI −31.1 to −14.2). Shuffled levels: 12%. Across three gradient steepnesses the fit beats `dimind` by 19–23 points. Pooling readings across a contact-built map does real work.
4. **Negative results are reported as results.** The lone-robot baseline wins on both lamps (+30.8 and +26.9). Broadcast is equivalent only at N = 50. The scorecard marks "failed", "mostly failed" and "not shown" verdicts plainly. ANTS and DARS reviewers rarely see this, and it should count in the paper's favour.
5. **The repository regenerates the numbers.** I re-ran `nomap` at N = 50, seed 11, and got the committed `culminatedFrac` 0.06 exactly. I recomputed the `oraclelp` − `oraclewin` contrast from `cycle_mech.json` and got −2.75 ± 5.61, matching `slugbot.tex:315`.

## Weaknesses

1. **[major] The touch-only control lacks the ingredient the paper now says matters.** Sec. 7 concludes that what the map supplies is "a body center that does not jump when contacts flicker" (`slugbot.tex:315`). The touch-only arm (`sims/v4-relay-cycle.html:270`) recomputes its center from the instantaneous touch vector at every step, with no smoothing. So the headline contrast, maps vs. touch alone (−33.8), mixes two things: non-local information and temporal stability.

   To separate them, I added one local arm in a scratch copy. It is touch-only steering with the touch-derived center and contact count low-pass filtered over τ = T = 4 s, with no communication. I ran it on the original 40 (N, seed) pairs, about 15 minutes on 4 cores:
   - culminated 40.5%, 4/40 succeed;
   - vs. plain touch-only: +15.6 ± 6.7;
   - vs. own maps: −18.2 ± 5.4 (t-based 95% CIs).

   The good news is that the maps' advantage survives a stronger local control. The bad news is that about half of the headline gap was smoothing, which any robot can do alone. This was exploratory and not pre-registered. τ was not tuned, and the filter is crude (relative vector in the compass frame), so treat it as indicative.
2. **[major] The structure still buries the contribution.** The oracle ladder and the pooled-gradient result are the transferable findings. In the paper they come only after the following:
   - the contract (Sec. 3);
   - the slug rules and a v1-era "Lessons" list (Sec. 4);
   - the full life cycle (Sec. 5);
   - map construction, map quality and scaling (Sec. 6).

   The first results figure (`fig_cycle_outcomes.png`) shows per-N success bars with wide Wilson CIs, which the text itself says not to read per N (`slugbot.tex:319`). The mechanism ladder has no figure; it appears only in three tables (`tab_mech`, `tab_held`, `tab_radio`). The PDF runs to 22 pages with 13 tables. The previous round's S4 (forest plot and re-lead) is marked "Not done" in `RESPONSE.md`.
3. **[major] Significance is capped by the missing task.** On both lamps a lone robot culminates more of the swarm. The paper says so, but the abstract and title still frame the work as steering a life cycle. For ANTS/DARS, "the collective cycle works, and a lone robot does better" is a hard sell. A mechanism claim does not need the collective to win: "persistence in a body estimate is necessary for a deforming contact collective to stay whole". The paper already has the evidence for that claim and should make it its headline.
4. **[minor] Stale sentences contradict the new results.**
   - Contribution 3 (`slugbot.tex:69`) still says the body "does sense the gradient collectively". M1(h) claimed this wording was replaced, and the PDF shows it (pdftotext line 82).
   - The "Runaway breakaways" lesson (`:159`) says "counting robots briefly out of contact is what keeps a slug together". M6 shows smoothing works about as well, so membership is not singled out.
   - `\iterNo` is still `02` (`:29`), so the footer and Appendix C say "iteration 02". Appendix C has no iteration-03 entry.
5. **[minor] Interior optimum read from tuning seeds.** "4 s best" (`:315`) rests on 1 s and 8 s costing 6–8 points on seeds 11–110. On held-out seeds, the comparable original-seed gaps of 5–6 points vanished (`oraclepos` −5.0 → −0.7; `oraclewin` −5.8 → +3.0). The lifetime optimum is likely partly the same artifact. Hedge it or rerun `ttl1`/`ttl8` on 121–220.
6. **[minor] "About equally well" hides a success-count gap.** On the primary endpoint the remembered body and the low-pass center differ by −2.8 ± 5.6. On success, `oraclelp` is 15/40 against `oraclewin`'s 23/40 (McNemar vs. own maps 16:2 vs. 9:3). The scorecard's "not shown" is fair. The prose in the abstract and conclusion should not read as equivalence: the ±10 margin was not tested here.

## Requests for the next version

1. Pre-register and run the smoothed touch-only arm (`nomaplp`) on held-out seeds at 4 N. Report it as the touch-only control in the abstract, alongside plain touch-only.
2. Re-lead the paper on the mechanism, with one forest-plot figure of paired Δ for every arm (oracle ladder, held-out, broadcast, combo, dim controls).
3. Make the text pass in Weakness 4 (three greps' worth).
4. Hedge or re-run the lifetime optimum on held-out seeds.

## Questions for the authors

1. Under touch-only steering, is the loss driven by the jumpy center or by the size estimate `cnt = n+1` (`v4-relay-cycle.html:270`)? Smoothing only one of them would tell.
2. With smoothing alone recovering most of the oracle gap, is the gossip machinery justified by the onset and culmination decisions (which use `m.en`/`m.esh` in every arm) rather than by steering? A touch-only-everywhere arm would show the full value of the map.
3. Does the dim-lamp fit degrade gracefully under broadcast radio? That combination is the one a build would actually run.

## The case for acceptance

The field has many aggregation rules and many cooperative-localization schemes. It has few results on what a *deforming* collective needs to know about itself in order to move as one. This paper has one such result, built on single-variable oracles and held-out seeds:

> Exact geometry is worthless if it covers only who you touch right now (2/40). What a contact collective needs is a body estimate that persists through flickering contact.

The gossiped map with entry lifetimes supplies that persistence for free, as a side effect of its expiry rule. My probe adds a second finding. Purely local smoothing of touch recovers about half the gap, and the shared, multi-hop map is needed for the other half (−18 points). So there is a "persistence" layer and a "reach" layer, and they can be separated. That is a design principle that transfers to Kilobot-style self-assembly, particle and modular robots, and any gossip centroid estimator (Aragues et al. 2012, as cited) used for control rather than estimation.

The dim-lamp result adds a second transferable finding. A contact-built map lets a body fit a gradient that individual temporal sensing reads 23 points worse, and that survives a shuffled-label control.

The work around these results is unusually honest:
- pre-registered predictions with failed verdicts printed in the paper;
- a baseline that beats the authors on both of their tasks;
- an equivalence test that mostly failed and is reported as such;
- every number regenerating from the repository.

A swarm audience would cite this for the mechanism and the methodology even without a task the collective wins. The problems left are framing, one missing control and three stale sentences. None needs a new system.

## Fixes that get this over the line

In priority order, smallest and highest leverage first:

1. **Text pass (one hour).** Fix `:69` ("senses collectively" → "uses pooled readings"), reconcile `:159`, set `\iterNo` to 03 and add Appendix C's iteration-03 entry, and hedge "4 s best".
2. **Add the smoothed touch-only control (about 30 min of compute, held-out seeds, pre-registered).** Then state the headline as two layers: local smoothing recovers X, and maps recover a further Y. My probe says Y ≈ 18 points. If that holds, the claim becomes *stronger and harder to attack*. Without the arm, the first hostile reviewer will run it.
3. **Re-lead around the mechanism (text and one re-plot).** A possible title: "Contact-gossiped body maps give a deforming robot swarm a center that survives flickering contact". Then:
   - make the forest plot of paired Δ the first results figure;
   - move Sec. 4 "Lessons" and the per-N bar figure to an appendix;
   - make the life cycle the testbed, not the claim, and present the lone-robot result as the open challenge in one sentence of the abstract.
4. **For ANTS/DARS only:** drop "This is a perspective" from the abstract and cut to the mechanism, the dim lamp and the radio budget. The scaling law and hardware sections can go to supplementary material. The Frontiers perspective can keep the full arc.

A task the collective must win (occlusion, or a site that needs k ≥ 3 robots) and a BEECLUST arm are the next paper. If this one claims the mechanism rather than the cycle, it does not need them.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 6 | Persistence-over-precision is a real, transferable mechanism and survives held-out seeds, but a lone robot wins both tasks and about half the touch-only gap is local smoothing (my probe), so the one-sentence claim is still framed around a cycle the collective doesn't need. |
| C2 | Clarity and narrative | 6 | Honest, readable prose and a useful scorecard, but the best result is buried after 6 sections in a 22-page, 13-table paper with no mechanism figure, and three stale sentences contradict the new results. |
