# Reviewer 2 — Review of "Slugbot: Body Maps Gossiped Along Contacts Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

## Summary

The submission simulates disk robots that run a *Dictyostelium*-like cycle. Starving robots relay clicks, stream into mounds, turn into slugs that crawl toward a lamp, and then culminate and disperse. Each robot keeps a private "body map". It builds the map by flooding compass-tagged contact lists between touching robots and relaxing them with a few Gauss–Seidel sweeps. The paper makes four claims:

1. The maps raise the culminated share from 25% (touch-only steering) to 59%.
2. What the maps supply is a centroid that does not jump when contacts flicker.
3. A plane fit across the map helps a slug climb a lamp gradient that gives no bearing.
4. The gossip rate needed scales as roughly √h/T.

The authors also concede that a lone robot does better on every task (89% and 79%).

This round answers the iteration-02 review with pre-registered runs, held-out seeds, an `oraclelp` arm and buildable-radio rows. That is real work. However, the central question an ANTS or DARS reader asks, "what does this collective do that cheaper things cannot?", still gets the answer "nothing yet". Several fixes the response says were made are not in the text. Below I show that the hardware-motivated channels still hand each robot the answer, and that the buildable airtime is understated about sevenfold.

## Strengths

- The sensing contract test is real. I ran `node experiments/test_contract.mjs` and all three checks passed, including the negative control.
- The paired design, held-out seeds (Table 9) and the pre-registration verdict table (Table 8) are better practice than most swarm papers. The authors report failed predictions ("mostly failed", "not shown").
- The paper is candid that a lone robot wins (abstract; Sec. 7, ¶4; Sec. 9).

## Weaknesses

1. **[critical] The collective has no function on any benchmark, so the paper's contribution is to compare two arms that both lose.** By the paper's own primary endpoint:
   - Lone phototaxis beats own maps by +30.8 points (CI +25.6 to +35.9; `numbers.tex` `\dCulPhoto`).
   - On the dim lamp, lone run-and-tumble beats the slug by +26.9 points (Table `tab:dim`).
   - At the half and double gradients the lone lead is +19.4 and +12.5.

   M4 ("a task one robot cannot solve") is "Not done" (RESPONSE.md). BEECLUST was promised as "the next baseline" (Sec. 9) and is still not run, even though Sec. 2 calls it "the closest neighbor … and a strong baseline". The headline "maps do real work" therefore means only that maps beat a weaker collective controller on a task that needs no collective.

2. **[critical] The channels still make the task individually solvable. Two hidden shortcuts from the last round are unchanged.**
   - *No occlusion.* `grep -c occlu sims/v4-relay-cycle.html` returns 0. In `observe()` (`v4-relay-cycle.html:402`), the lamp bearing is computed from true geometry through any number of robot bodies, so an interior robot in a 50-robot mound reads a clean bearing. This is why every lone arm wins, and why the map's only job is cohesion.
   - *Turning in place does not deafen.* Speed is `u.v = hypot(wx,wy) + |w|·0.01` (`:439`). At the 60°/s ambiguity-resolving turn this gives ≈0.01, against a deafness threshold of 0.3 r/s. So the one manoeuvre that exists to make hearing work runs with motors on and microphones live.
   - *Lamp range is a no-op at N = 20.* The arena scales as `area = P.n*90` (`:373`), so every point lies within 60 r. Table `tab:robust` shows "Unlimited light range" +0 ± 0 at N = 20, yet Contribution 5 (l.71) still advertises "the lamp has a finite range".
   - None of these appears in RESPONSE.md.

3. **[major] The buildable radio budget in the abstract is a whole-run average, about 7× below the rate during the slug phase.** The abstract says "about 11 bytes/s per robot". I ran `bcast` at N = 50, seeds 11/22/33/44 with `/tmp/scratch3-reviewer2/run2.mjs`, which reads the harness's own `bytesSlug` field:
   - In-slug rate per robot: **80.8, 100.5, 84.8 and 74.1 B/s**.
   - Whole-run averages for the same runs: 11.5, 16.6, 13.2 and 10.7 B/s.

   The committed rows agree: `bytesSlug` is 79 B/s at N = 35 and 83 B/s at N = 80 (`cycle_robust.json`). The N = 50 rows lack the field because they "predate it" (RESPONSE S6). At N = 80 even the whole-run average is 22 B/s, not 11. The caveat in Sec. 7.3 does not stop the abstract and Conclusion from quoting the misleading number. The radio also has no MAC, contention or collision model, so "buildable" is asserted rather than shown.

4. **[major] Pairing is perfect in every headline run.** `pairerr:0` is the default (`:303`). The contract table (Table 1) lists "a share names a wrong, nearby robot" as a modelled imperfection, but the Appendix parameter table omits it, and every number in the abstract assumes perfect contact identity. That identity is not something a Velostat strip can sense. The hardware plan (`hardware/DESIGN.md:162`) pairs by ESP-NOW time coincidence and names its failure mode as "several contacts start at once". That is exactly what happens during mound formation. The sim instead draws errors i.i.d. at contact onset, from any robot within 6 r (`:388`). The model therefore tests the wrong failure.

5. **[major] The response claims fixes that are not in the paper.**
   - RESPONSE M1(e) says "'Built only from contact' … Removed". The abstract's second sentence still asks about "a map of the body, built by each robot from physical contact alone" (`slugbot.tex:52`). The site still says "body maps built only from contact" and "robots that share nothing but contact … crawl as one slug … no shared map" (`site/index.html:7`, `:78`).
   - RESPONSE M1(g) says "Hardware-honest" is now "hardware-motivated". Sec. 3 still says the channels "are built to be hardware-honest" (`slugbot.tex:100`).
   - The footer and Appendix say "iteration 02" (`\iterNo{02}`, `slugbot.tex:29`) in an iteration-03 paper.

   These are small, but the authors' own record (Sec. 1, ¶3) is that "the words around the numbers said more than the code supported", and that is still true.

6. **[major] The "swarm" breaks into slugs of about ten robots, and this gets worse with N.**
   - In own-map runs the first culminating body is 42%, 30%, 27% and 14% of N at N = 20, 35, 50 and 80, with 0.9 to 3.9 slugs per run (`tab_cycle`).
   - I ran the default cycle at N = 120 (seeds 11–44). The culminated share was 48, 45, 42 and 52%, and 1/4 runs succeeded. The first body held **6.7–10%** of N (8–12 robots) and there were **5–6 slugs**.
   - A first body of 8–12 robots sits barely above `nmin = 8`, the minimum mound.

   "Steer a robot swarm" (title) is not what happens. Fragments near the onset threshold creep to the lamp. Nothing beyond N = 120 has been tried, by me or by the authors.

7. **[major] The secondary endpoint is close to tautological, and a stricter threshold reverses it.** Culmination fires when 20% of a robot's map is in the 5 r lit disc, and success is "front within 5 r". At 3 r (`tab_thresh`), own maps succeed in **2/40** runs and lone phototaxis in 16/40. The only endpoint on which the collective "beats" the lone robot (55% vs 72% success) is an artefact of where the line is drawn. The paper reports this table but does not discuss it.

8. **[major] The dim-lamp evidence for "the slug uses its pooled readings" confounds pooling with heading agreement.** Consider the controls that remove pooling:
   - `dimind` gives each slug robot its own random run-and-tumble heading (`:265–266`).
   - `dimperm` shuffles levels independently on each robot (`:168`), so each robot fits a different plane.
   - "Random fixed heading" draws a different `rh` per robot (`:144`).

   Every control therefore also destroys consensus on the heading of a body that is physically coupled, and a slug pulled in N directions stalls. No control keeps the heading shared but removes the spatial information, for example gossiping each robot's *temporal* gradient into the map. The 23-point gap may measure coordination, not sensing. Even taken at face value, the slug still loses to a lone robot by 27 points.

9. **[major] "Maps matter" is tied to one hand-built controller, and the mechanism the paper settles on is generic smoothing.** The touch-only arm feeds Eq. 1–2, a controller tuned by hand for a centroid (Sec. 7, ¶2), with a 2 r contact vector and a size of n + 1 (`:270`). To be fair, I tried one alternative touch-only parameterisation before running it: assume the robot sits on the edge of a 12-robot body (|C| = blob radius, size 12). It also failed:

   | N | My touch-only variant | Own maps (paired) | Paired change |
   | --- | --- | --- | --- |
   | 20 | 33.5% | 55.5% | −22.0, sd 30 |
   | 50 | 25.6% | 60.4% | −34.8, sd 19 |

   (10 seeds per size.) So the gap is not an accident of that one scaling, and I concede that much. But the explanation the paper now gives is that the maps provide "a body center that does not jump when contacts flicker". A low-pass filter on the contact centroid gets most of the way there (−8.6 vs −27.5; Table `tab:mech`), and `oraclewin` is +3.0 on held-out seeds. Any control engineer filters a noisy centroid. The result is "estimate the centroid with memory", which is not a swarm-robotics finding.

10. **[minor] The statistics are adequate for direction but not for scope.**
    - The paper makes 50+ paired comparisons without a Holm correction (S3, "Not done").
    - It uses 10 seeds per N for the main table.
    - On held-out seeds, own maps fall from 59% to 51% culminated and from 29 to 25 successes out of 40. The abstract's 59% is the tuned-seed figure.
    - The "held-out" seeds 121–220 had already been run for `default` at N = 20 and 50 in iteration 02 (`SEEDS20` in `cycle_robust`, `run_sweeps.mjs:24`). They were not unseen, only untuned-on.
    - The scaling law still cannot separate h from N (log N fits with R² equal to that of log h, Sec. 6.3). The 1/T part is what any epidemic-flooding argument predicts.

## Requests for the next version

1. Add occlusion of the lamp (and ideally sound) by robot bodies. Then rerun `default`, `photo` and `nomap`. Report the paired lone-vs-collective CI.
2. Run a pre-registered task a single robot cannot do, such as an occluded site or a k-robot site, against fully lone and BEECLUST arms at N ≥ 50.
3. Report in-slug airtime (`bytesSlug`) for every broadcast row and quote it in the abstract. Add a simple shared-channel collision model.
4. Use a pairing-error model of correlated, simultaneous-onset coincidence matching. Put a non-zero pairing error in the headline defaults.
5. Add a dim-lamp control with a shared heading and no spatial pooling.
6. Make deafness depend on angular velocity.
7. Report N = 120–200 and the size distribution of slugs.
8. Make the text actually match RESPONSE M1(e) and M1(g), and fix `\iterNo`.

## Questions for the authors

1. Why is pairing error zero in the defaults when the contract table lists it as a modelled imperfection?
2. What is the in-slug broadcast rate at N = 50 and N = 80, and what frame size and collision rate does that imply for ESP-NOW with 50 senders?
3. With occlusion, does any lone baseline still beat the slug?
4. At 3 r, own maps succeed in 2 of 40 runs. Do slugs ever enter the lit disc, or do they stop at its edge by construction of the 20% trigger?
5. Which result in this paper would a BEECLUST implementation fail to reproduce?

## Why this should not be accepted

1. **No demonstrated function (W1, W7).** On every task, and on the only endpoint where the collective looks competitive once the threshold moves, a robot that ignores the collective does better.
2. **The channels give each robot the answer (W2, W4).** Without occlusion and with perfect pairing, the benchmark cannot reward a body map. Last round's channel findings are unanswered.
3. **The buildable claims are overstated (W3, W6).** Airtime is about 7× higher in the slug than the abstract says, and at N ≥ 80 the "swarm" is a handful of ten-robot fragments.
4. **The mechanism is generic (W9).** "Smooth your centroid" plus link-state flooding of compass-tagged contact lists on a lattice is not a new idea. The paper itself says "each ingredient has precedent" (l.93), and its stated delta is a combination of them.
5. **Text and response are not reliable (W5).** Fixes that the response lists as done are absent from the abstract, Sec. 3 and the site.

## What it would take to change my mind

- With occlusion on, a pre-registered task where own maps beat tuned lone and BEECLUST baselines, with a paired CI excluding zero at N ≥ 50, under the broadcast radio and non-zero pairing error.
- A sensing control that keeps the heading shared, showing that the plane fit adds information and not just agreement.
- In-slug airtime in the abstract, with a collision model.
- Positioning against the closest prior work, each reference checked: contact-mediated messaging in modular robots, such as digital-hormone control (Shen et al., CONRO, from memory); and emergent taxis in connected swarms (Bjerknes, Winfield & Melhuish, from memory; still uncited).

*Probes (scratch copy `/tmp/scratch3-reviewer2/repo`):*
- `nomap: 2` variant (edge assumption, size 12), N = 20 and 50, seeds 11–110, in `nomap2.jsonl`.
- `default` at N = 120 and `bcast` at N = 50, seeds 11–44, in `probe.jsonl` (driver `run2.mjs`, unmodified snapshot code).
- A sector-sharing check (`sector.mjs`) found no two contacts sharing a sector, so I dropped that concern.
- `test_contract.mjs` passed.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 5 | Contract test holds and maps keep their lead under stress, but there is still no occlusion, turning does not deafen, pairing is perfect by default, airtime is understated about 7× and the text contradicts the response. |
| R2 | Novelty and positioning | 5 | Obvious neighbours are now cited, but the delta is a combination of known parts and its stated mechanism is centroid smoothing; there is no BEECLUST run and emergent taxis/contact-messaging precedents are still missing. |
