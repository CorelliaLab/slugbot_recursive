# The Champion — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

## Summary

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

## Strengths

1. **The paper now has a control that can fail, and the map passes it.** Last round the map was praised but not tested (iter_00 meta, point 2). The `nomap` arm (`v4-relay-cycle.html:255`) changes only the steering signal. Onset, culmination trigger and give-up stay the same, so it is a one-variable ablation. The effect is large and holds whatever bar you set. I re-scored the committed runs and added a second condition: the first culminating body must also hold ≥20% of N. Under that rule own maps score 18/40 and touch-only 0/40. At ≥33% it is 10 vs 0. This is the paper's best result. It does not depend on the arbitrary success threshold.

2. **"Membership with memory, not geometry" is a real, transferable insight, and it survives a sharper test than the authors ran.** Sec. 7 argues that the map's value is remembering which robots belong to the body. To test this inside the geometry, and not only through the give-up rule, I made a scratch variant of the exact-position oracle (`posc`). It computes the true COM over only those map members that are currently in the robot's touching component. It keeps the map's full member count, so give-up and the size estimate are unchanged. On N = 35 and 50, 10 seeds each, paired with committed runs:
   - `posc` succeeds in **2/20**, against 17/20 on own maps and 11/20 with `oraclepos`.
   - Its culminated share is −26.0 ± 7.2 pts against own maps.
   - Retention is 0.45, against 0.91 on own maps.

   So the COM itself must include robots that are briefly out of contact. This is unpublished scratch evidence, from my patch to `sims/` in `/tmp/scratch1-champion/`. It strongly supports the authors' story, and it turns a hypothesis into a mechanism. Designers of any gossip-based collective estimator could reuse it: hysteresis in membership is a feature.

3. **The scaling section is now honest and useful.** The free fit replaces the v2 "h/T law", and √h/T is preferred with stated R² values. The 1/(1−p) factor is tested on held-out loss levels (Table 4: 0.83 vs fit 0.85 at 0% loss, 1.52 vs 1.38 at 40%). The h–N collinearity is stated, and so is the failed attempt to break it with elongated blobs (Sec. 6.4). It gives a hardware airtime budget (≈0.91 Hz for 50 robots, 4 s lifetimes) that a builder can use.

4. **Hardware honesty became a result.** In Table 7, the deaf-while-driving model plus listening pauses gives a quantitative finding that is useful beyond this project: deafness without pauses drops N = 20 to 1/20, and pauses recover most of it. Pairing error at 5% moves culminated share by +1 ± 8 and −1 ± 9 pts. The paper says it rests most on hearing, and that is what the data show.

5. **Reproducibility is exemplary for the venue.** Every number is a generated macro and the contract is test-checked. The response document says plainly what was *not* done (S6, bootstrap CIs, Dictyostelium-robotics citation).

## Weaknesses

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

## Requests for the next version

1. In the abstract and conclusion, report the first-body share and the number of slugs next to the success rate. Either add a body-size condition to Table 6, or say "at least half the swarm culminates, usually in two to four bodies".
2. Replace "three runs in four" with the pooled 40/60 figure, or report both samples.
3. Move Sec. 7's maps / touch-only / oracle comparison to directly follow Sec. 6.1. Move "From blob to slug" and the Lessons list to the appendix or a short "design notes" box.
4. Add one oracle with membership memory: the true touching component, unioned over the last T seconds. This is the clean test of "what the body is matters more than where it is", and it costs one condition (40 runs).
5. Decide the venue framing. For ANTS/DARS, drop "not a result" and the iteration footer.

## Questions for the authors

1. In successful runs, do the later culminating bodies reach the lamp independently, or are they fragments of one slug that split during migration? `maxSlugs` cannot tell these apart.
2. The touch-only arm still uses the map for onset, culmination and give-up. How does it do if those also become local, for example culmination when the robot itself is lit? Is that comparison worth reporting as a second, stricter control?
3. `oraclepos` is worse on culminated share with a CI that excludes zero. Have you looked at per-robot COM jump magnitudes in the two arms? The "smoothing" hypothesis predicts larger jumps for the oracle.

## The case for acceptance

The swarm-robotics literature has many aggregation rules and many localisation schemes. This paper supplies a clean, cheap primitive connecting them: **a body map built from who-touches-whom-at-what-bearing, gossiped only along the contact graph it measures**. It shows, with a paired control, that the primitive is necessary for a collective to hold together through migration. The most interesting finding, and the one the paper should lead with, is that the map's value is not accuracy. Exact positions do not help. A COM that keeps briefly lost members helps a great deal, and my `posc` probe shows that removing them from the COM collapses success from 17/20 to 2/20. The map's lag is doing useful work. That message carries over to Kilobot-style self-assembly, modular robots and any gossip-based estimator in a body that keeps reshaping.

The supporting pieces lift this above a demo:
- a message-rate law with held-out validation and a stated confound;
- a sensing contract enforced by a test with a negative control;
- hardware stress tests that change the paper's conclusions (hearing, not pairing, is the risk);
- a repository in which every number regenerates.

The authors also did the harder thing last round. They added controls that could have sunk the story, and they reported a negative oracle result instead of hiding it. That is the behaviour a venue should reward. The remaining problems are mostly about how results are stated, not whether they are true, so they can be fixed in a revision.

## Fixes that get this over the line

1. **State the fragmentation in the headline (text only).** Abstract: "...succeed in about two runs in three (40/60), meaning at least half the swarm culminates, usually as two to four slugs. Steering on touch alone, 1/40 succeed." This removes the one overclaim a hostile reviewer will find first.
2. **Lead with the control (restructure, no new runs).** Order: contract → map → *maps vs touch-only vs oracles* → scaling → hardware stress → life cycle and biology table. Move v1-era material to the appendix.
3. **Run the membership-memory oracle (one condition, about 40 runs).** If a windowed touching-component oracle matches own maps, the paper has a mechanism, not a hypothesis. My `posc` probe suggests it will.
4. **Add a body-size column or condition to Table 6 (re-scoring, no new runs).** Own maps lead touch-only 18–0 even when the first body must be ≥20% of N. Showing this pre-empts the fragmentation objection.
5. **A BEECLUST arm is optional for this paper.** Name it as the next experiment rather than an omission. The comparative claims do not need it.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 7 | Contact-gossiped map with "membership memory over geometry" is a real, transferable result backed by a one-variable control (29 vs 1/40), but the "swarm" headline overstates what is mostly multi-slug fragmentation, and there is no external baseline. |
| C2 | Clarity and narrative | 7 | Clear prose and generated tables, but the strongest result sits in Sec. 7 behind v1-era material and version history, and Fig. 3 invites a per-N reading. |
