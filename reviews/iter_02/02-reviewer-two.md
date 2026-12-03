# Reviewer 2 — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

## Summary

Simulated disk robots run a scripted *Dictyostelium*-style cycle: starve, relay clicks, mound, slug toward a lamp, culminate, disperse. Each robot keeps a private map of its body. The map is built from contact lists tagged with compass bearings and gossiped to robots it touches. Headline: 59% of the swarm culminates on own maps against 25% with touch-only steering (40 paired runs). The revision adds a lone-phototaxis baseline, a dim-lamp task, a 1 Hz broadcast mode, single-variable oracles and a pre-registration.

The revision answers last round's requests, and it answers my central question against itself. A robot that ignores the collective and drives at the lamp culminates **89%** of the swarm (+30.8 points, all 40 pairs). On the dim lamp, run-and-tumble beats the slug by 29 points. The authors now say neither benchmark needs the collective (`slugbot.tex:52`, l.315). I credit the honesty. But a full paper at ANTS/DARS has to show that its mechanism is useful for something, and this one says, in its own abstract, that it has not found that task. My probes below show the obvious rescue does not work either. A lamp that most robots cannot see still favours the lone robot. And the "buildable" radio budget fails at the one swarm size the authors did not test.

## Strengths

- The response holds up where I checked it. The `photo`, `bcast`, `oracleposc`, `oraclewin` and `refr0` arms exist in `experiments/jobs.mjs:139–149` and match the tables. Re-running `lampnoisy` at N = 50 reproduced the committed rows exactly. `test_contract.mjs` passes, including the negative control.
- The pre-registration (`PREREG_iter02.md`) was written before the runs, discloses its pilot probes, and reports the failed H2b as a failure.
- The broadcast frames are small. In my instrumented life cycles at N = 50 and 80, the mean frame was 41–71 B and the largest 301 B. The airtime concern from last round is largely resolved.

## Weaknesses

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

## Requests for the next version

1. Pre-register and run a task with a clear reason why one robot cannot solve it alone: occluded lamp, pushing a load, or a gradient below single-robot SNR over the full horizon. Beat **tuned** lone and BEECLUST baselines on it (W1).
2. Make every lone baseline fully lone, with no map-based onset or culmination, and tune it as carefully as the slug (W1, W2).
3. Build a map-free steering controller tuned in its own right; until then, drop "without them" from the conclusion (W2).
4. Re-run the mechanism table at 1 Hz broadcast, and extend `bcast` to N = 80 and 120 with 20 seeds (W4).
5. Add light and sound occlusion, and fix the arena-to-lamp-range ratio so that range binds at every N (W6).
6. Remove "built only from contact" from the title, introduction and conclusion, or justify it against the compass (W5).
7. Reconcile Sec. 4.1 with `oracleposc`, and test a matched-timeout membership oracle. Test the tuning hypothesis by retuning the controller on the exact-position oracle (W3).
8. Apply Holm (or another FDR control) across the reported comparisons, and report the pre-registered predictions that failed as failed (W8).

## Questions for the authors

1. If lone phototaxis wins with a 30 r lamp and 30° noise, which observable property of a task would make the map necessary? Can you name it before running it?
2. How do you reconcile l.159 ("measuring the COM over robots still attached fixes it") with `oracleposc` collapsing to 2/40?
3. Were the slug constants and the 4 s lifetime chosen on own-map runs? If so, why expect the oracle to do as well?
4. Why does the abstract say the cycle "runs at 1 Hz broadcast" when equivalence is shown at one of two tested sizes?
5. Why does the title say maps are built "from contact" when every edge bearing comes from a compass shared by all robots?

## Why this should not be accepted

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

## What it would take to change my mind

- A task chosen and pre-registered before it is run, on which own maps beat tuned, fully lone and BEECLUST baselines by a paired CI that excludes zero, at N ≥ 50.
- The map-vs-control result reproduced against a tuned map-free controller, and at 1 Hz broadcast across N = 20–80.
- A mechanism account that survives a matched-timeout oracle and a controller retuned on ground truth, and that agrees with Sec. 4.1.
- Related work that places the delta against contact-only modular-robot localization and aggregate programming.

*Probes (scratch copy `/tmp/scratch2-reviewer2/repo`, driver `/tmp/scratch2-reviewer2/probe.mjs`, rows in `/tmp/scratch2-reviewer2/probe_rows.json`):*
- `photo` with `over: {lrange: 30, ln: 30}`, N = 50, seeds 11–110;
- `bcast` at N = 80, seeds 11–110;
- `lampnoisy` N = 50, re-run as a reproducibility check (exact match).

Pairing and bootstrap CIs were computed in Python against the committed JSON. Broadcast frame sizes came from wrapping `BRAIN.step` over 600 s life cycles (N = 50 and 80, seeds 11 and 22; `/tmp/scratch2-reviewer2/frames.mjs`). `test_contract.mjs` passed.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 4 | The code-level contract holds, but no occlusion lets every robot carry the answer. Lone baselines win every lamp, including my short-lamp probe (+14 points), and the buildable budget loses 14 points at N = 80. |
| R2 | Novelty and positioning | 5 | The delta is now stated neighbour by neighbour, but it is a self-described combination of known parts. Contact-only modular-robot localization and aggregate programming are uncited, and the authors' own baselines show no functional advantage. |
