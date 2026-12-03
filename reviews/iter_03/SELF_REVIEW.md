# Self-review: Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle

*December 2, 2026 · Claude Opus 5.5 reviewers, no memory of the project*

## How this review was made

Each review was written by a separate instance of Claude Opus 5.5 started fresh, with no memory of building this project and no access to the conversation that produced it. Reviewers 1–5 worked independently and in parallel on a read-only snapshot of the whole repository at commit a56812e (paper, simulations, experiments, hardware, site), following a shared brief and a persona. The meta-reviewer read the repository and the five reviews afterwards. Reviews are published unedited. One caveat: the reviewers are the same model that did the implementation, so they may share its blind spots. Treat this as a rehearsal for human peer review, not a substitute.

Per-review files are in this folder; the page version is at https://corellialab.github.io/slugbot_recursive/review.html. The process is described in [`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md).

## Summary

| # | Reviewer | Role | Recommendation | Confidence |
| --- | --- | --- | --- | --- |
| 1 | The Advisor | Lab PI | Major revision | 4 / 5 |
| 2 | Reviewer 2 | Hostile expert | Reject | 4 / 5 |
| 3 | The Champion | Ally reviewer | Minor revision | 4 / 5 |
| 4 | The Builder | Industry engineer | Major revision | 4 / 5 |
| 5 | The Naturalist | Subject-matter expert (Dictyostelium biologist) | Minor revision | 4 / 5 |
| 6 | The Postdoc | Meta-reviewer | Major revision | 4 / 5 |

---

## 1. The Advisor (Lab PI)

*Settles for nothing but the best; red-marks everything to build an exceptional researcher.*

**Reviewer:** The Advisor · **Recommendation:** Major revision · **Confidence:** 4 / 5

### Summary

The manuscript asks what a private, contact-gossiped body map contributes when a robot swarm runs a *Dictyostelium*-style cycle: feed, relay, stream, slug, culminate, disperse. The headline is 59% of the swarm culminating on own maps against 25% with touch-only steering (40 paired runs). Since the last round the authors have done four things. They reran four arms on held-out seeds 121–220, and the "maps beat the oracle" gap vanished. They added an `oraclelp` arm, which shows that smoothing recovers about as much as remembered membership. They added two dim-lamp controls and a steepness axis. They ran broadcast at every N, plus an "everything at once" stress test. A lone robot still beats the collective on both lamps, and the paper says so plainly.

I checked the following. `node experiments/test_contract.mjs` passes. `python3 experiments/plot.py` run on a copy regenerates `paper/generated/` byte-identically, except for three recording-dependent figures it skipped. I re-ran 6 life cycles (N = 50, seeds 11/22/33, `bcast` and `default`), and they reproduce the committed rows exactly. I also recomputed several pooled and split statistics from the committed JSON.

This round has real science in it. The held-out-seed experiment overturned one of your own claims, and you printed that. Where the work still falls short is at the seams. Three fixes promised in RESPONSE.md did not reach the text. The headline number comes from the seeds you tuned on. The mechanism table has not been replicated on the seeds that just showed you how large seed artifacts are.

### Strengths

1. **The held-out-seed experiment is exemplary.** It was declared in `PREREG_iter03.md` before it ran. It confirmed the large effect (touch-only −32.7 vs −33.8 points) and dissolved the small one (oracle −0.7 vs −5.0), and the paper reports both (`slugbot.tex:307`, `:315`). Keep this exactly as it is.
2. **You retracted a claim when your own data turned against it.** The membership story became "a center that does not jump" (`:315`), with $-2.8 \pm 5.6$ reported as "not shown" in Table `tab:prereg`. Students rarely do this unprompted.
3. **The pre-registration scorecard** (`:373–397`) lists failed and "mostly failed" verdicts next to the ones that held. This is the right standard.
4. **The honest negative baseline is still in place.** The abstract still says "neither benchmark needs the collective yet". The steepness axis was pre-registered so that it could have rescued the collective, and it did not.
5. **Everything regenerates.** Macros come from JSON, `plot.py` now asserts seed counts (`plot.py:508`, `:702`), and the sims are deterministic (verified above).

### Weaknesses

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

### Requests for the next version

1. Make a truth pass driven by grep. Every phrase RESPONSE.md says was removed must be absent from `slugbot.tex`, `README.md` and `site/`. Also fix `\iterNo`.
2. Lead with held-out or pooled estimates. Mark 59% as the tuning-seed figure.
3. Rerun `cycle_mech` on seeds 121–220, pre-registered. Drop any claim that does not replicate.
4. Add a dim-lamp control that keeps heading agreement but removes gradient information.
5. Report the broadcast effect pooled across N in the abstract, and give slug-phase airtime from `bytesSlug`.
6. Apply Holm to the pre-registered family. Add a stratified (CMH or mixed-model) estimate for the three headline contrasts.

### Questions for the authors

1. Why are own maps lower on held-out seeds at all four N, by 6 to 10 points? Is there a per-seed structure (arena layout, pacemaker placement) that makes seeds 11–110 easier? If so, the tuning disclosure matters more than you allow.
2. If the plane fit is replaced by a fit to a shared random field, how much of `dim`'s 52% remains?
3. Last round I asked for a pre-registered N = 200 prediction for lone phototaxis against own maps. Will you run it? It is still the cheapest test of whether the collective ever wins.

### Red pen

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

### What would make me proud

You are one experiment away from a paper I would send to DARS with my name on it, and it is not a new feature. It is replicating the mechanism table on the held-out seeds, and then letting the abstract say only what survives. Show me a dim-lamp result in which a slug that *agrees with itself* but has no information fails, while the fitted slug succeeds. Then "pooling" will be a finding and not a hope. Show me a response letter in which every "Done" can be checked with grep. Above all, find the task in open problem 6 where a lone robot cannot win, choose it before you run it, and accept whatever it says. The honesty in this draft is already rare, and the analysis now needs to be as careful as the writing.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | Negative results are stated honestly, but the abstract and contributions keep three wordings the response says were removed, lead with tuning-seed 59% (held-out 51%), read an N trend from noise, and quote a run-average airtime about 7× below slug phase. |
| A2 | Statistical and experimental rigor | 7 | Paired, pre-registered, TOST and held-out design is strong. The mechanism table is unreplicated on held-out seeds after seed artifacts of 4–9 points, the dim-lamp controls confound pooling with consensus, and there is no multiplicity or stratified analysis. |

---

## 2. Reviewer 2 (Hostile expert)

*Brilliant, nitpicking and negative; argues for rejection, but only with true, evidenced points.*

**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

### Summary

The submission simulates disk robots that run a *Dictyostelium*-like cycle. Starving robots relay clicks, stream into mounds, turn into slugs that crawl toward a lamp, and then culminate and disperse. Each robot keeps a private "body map". It builds the map by flooding compass-tagged contact lists between touching robots and relaxing them with a few Gauss–Seidel sweeps. The paper makes four claims:

1. The maps raise the culminated share from 25% (touch-only steering) to 59%.
2. What the maps supply is a centroid that does not jump when contacts flicker.
3. A plane fit across the map helps a slug climb a lamp gradient that gives no bearing.
4. The gossip rate needed scales as roughly √h/T.

The authors also concede that a lone robot does better on every task (89% and 79%).

This round answers the iteration-02 review with pre-registered runs, held-out seeds, an `oraclelp` arm and buildable-radio rows. That is real work. However, the central question an ANTS or DARS reader asks, "what does this collective do that cheaper things cannot?", still gets the answer "nothing yet". Several fixes the response says were made are not in the text. Below I show that the hardware-motivated channels still hand each robot the answer, and that the buildable airtime is understated about sevenfold.

### Strengths

- The sensing contract test is real. I ran `node experiments/test_contract.mjs` and all three checks passed, including the negative control.
- The paired design, held-out seeds (Table 9) and the pre-registration verdict table (Table 8) are better practice than most swarm papers. The authors report failed predictions ("mostly failed", "not shown").
- The paper is candid that a lone robot wins (abstract; Sec. 7, ¶4; Sec. 9).

### Weaknesses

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

### Requests for the next version

1. Add occlusion of the lamp (and ideally sound) by robot bodies. Then rerun `default`, `photo` and `nomap`. Report the paired lone-vs-collective CI.
2. Run a pre-registered task a single robot cannot do, such as an occluded site or a k-robot site, against fully lone and BEECLUST arms at N ≥ 50.
3. Report in-slug airtime (`bytesSlug`) for every broadcast row and quote it in the abstract. Add a simple shared-channel collision model.
4. Use a pairing-error model of correlated, simultaneous-onset coincidence matching. Put a non-zero pairing error in the headline defaults.
5. Add a dim-lamp control with a shared heading and no spatial pooling.
6. Make deafness depend on angular velocity.
7. Report N = 120–200 and the size distribution of slugs.
8. Make the text actually match RESPONSE M1(e) and M1(g), and fix `\iterNo`.

### Questions for the authors

1. Why is pairing error zero in the defaults when the contract table lists it as a modelled imperfection?
2. What is the in-slug broadcast rate at N = 50 and N = 80, and what frame size and collision rate does that imply for ESP-NOW with 50 senders?
3. With occlusion, does any lone baseline still beat the slug?
4. At 3 r, own maps succeed in 2 of 40 runs. Do slugs ever enter the lit disc, or do they stop at its edge by construction of the 20% trigger?
5. Which result in this paper would a BEECLUST implementation fail to reproduce?

### Why this should not be accepted

1. **No demonstrated function (W1, W7).** On every task, and on the only endpoint where the collective looks competitive once the threshold moves, a robot that ignores the collective does better.
2. **The channels give each robot the answer (W2, W4).** Without occlusion and with perfect pairing, the benchmark cannot reward a body map. Last round's channel findings are unanswered.
3. **The buildable claims are overstated (W3, W6).** Airtime is about 7× higher in the slug than the abstract says, and at N ≥ 80 the "swarm" is a handful of ten-robot fragments.
4. **The mechanism is generic (W9).** "Smooth your centroid" plus link-state flooding of compass-tagged contact lists on a lattice is not a new idea. The paper itself says "each ingredient has precedent" (l.93), and its stated delta is a combination of them.
5. **Text and response are not reliable (W5).** Fixes that the response lists as done are absent from the abstract, Sec. 3 and the site.

### What it would take to change my mind

- With occlusion on, a pre-registered task where own maps beat tuned lone and BEECLUST baselines, with a paired CI excluding zero at N ≥ 50, under the broadcast radio and non-zero pairing error.
- A sensing control that keeps the heading shared, showing that the plane fit adds information and not just agreement.
- In-slug airtime in the abstract, with a collision model.
- Positioning against the closest prior work, each reference checked: contact-mediated messaging in modular robots, such as digital-hormone control (Shen et al., CONRO, from memory); and emergent taxis in connected swarms (Bjerknes, Winfield & Melhuish, from memory; still uncited).

*Probes (scratch copy `/tmp/scratch3-reviewer2/repo`):*
- `nomap: 2` variant (edge assumption, size 12), N = 20 and 50, seeds 11–110, in `nomap2.jsonl`.
- `default` at N = 120 and `bcast` at N = 50, seeds 11–44, in `probe.jsonl` (driver `run2.mjs`, unmodified snapshot code).
- A sector-sharing check (`sector.mjs`) found no two contacts sharing a sector, so I dropped that concern.
- `test_contract.mjs` passed.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 5 | Contract test holds and maps keep their lead under stress, but there is still no occlusion, turning does not deafen, pairing is perfect by default, airtime is understated about 7× and the text contradicts the response. |
| R2 | Novelty and positioning | 5 | Obvious neighbours are now cited, but the delta is a combination of known parts and its stated mechanism is centroid smoothing; there is no BEECLUST run and emergent taxis/contact-messaging precedents are still missing. |

---

## 3. The Champion (Ally reviewer)

*Objective, but wants good work accepted; names what's strong and the smallest fixes that pass review.*

**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

### Summary

Simulated disk robots run a *Dictyostelium*-style cycle: starvation, click relay, streaming, mound, slug, phototaxis, culmination, stalk and spores. Every decision sits behind a sensing contract that a test enforces. Each robot gossips its contact list, with compass bearings, only to robots it touches, and lays out a private map of "its" body. The paper asks what that map contributes.

What this iteration adds:
- held-out seeds 121–220;
- a smoothing-vs-membership oracle (`oraclelp`);
- dim-lamp controls that can fail (`dimind`, `dimperm`) and a gradient-steepness axis;
- broadcast radio at all four N, an "everything at once" stress row, and the mechanism contrasts re-run under broadcast;
- realized stalk share and a pre-registration scorecard (Table `tab:prereg`).

I checked the response against the repository and ran one new control (below). Most of the response holds. The weak spots are a few stale sentences and the structure, which still buries the best result.

### Strengths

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

### Weaknesses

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

### Requests for the next version

1. Pre-register and run the smoothed touch-only arm (`nomaplp`) on held-out seeds at 4 N. Report it as the touch-only control in the abstract, alongside plain touch-only.
2. Re-lead the paper on the mechanism, with one forest-plot figure of paired Δ for every arm (oracle ladder, held-out, broadcast, combo, dim controls).
3. Make the text pass in Weakness 4 (three greps' worth).
4. Hedge or re-run the lifetime optimum on held-out seeds.

### Questions for the authors

1. Under touch-only steering, is the loss driven by the jumpy center or by the size estimate `cnt = n+1` (`v4-relay-cycle.html:270`)? Smoothing only one of them would tell.
2. With smoothing alone recovering most of the oracle gap, is the gossip machinery justified by the onset and culmination decisions (which use `m.en`/`m.esh` in every arm) rather than by steering? A touch-only-everywhere arm would show the full value of the map.
3. Does the dim-lamp fit degrade gracefully under broadcast radio? That combination is the one a build would actually run.

### The case for acceptance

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

### Fixes that get this over the line

In priority order, smallest and highest leverage first:

1. **Text pass (one hour).** Fix `:69` ("senses collectively" → "uses pooled readings"), reconcile `:159`, set `\iterNo` to 03 and add Appendix C's iteration-03 entry, and hedge "4 s best".
2. **Add the smoothed touch-only control (about 30 min of compute, held-out seeds, pre-registered).** Then state the headline as two layers: local smoothing recovers X, and maps recover a further Y. My probe says Y ≈ 18 points. If that holds, the claim becomes *stronger and harder to attack*. Without the arm, the first hostile reviewer will run it.
3. **Re-lead around the mechanism (text and one re-plot).** A possible title: "Contact-gossiped body maps give a deforming robot swarm a center that survives flickering contact". Then:
   - make the forest plot of paired Δ the first results figure;
   - move Sec. 4 "Lessons" and the per-N bar figure to an appendix;
   - make the life cycle the testbed, not the claim, and present the lone-robot result as the open challenge in one sentence of the abstract.
4. **For ANTS/DARS only:** drop "This is a perspective" from the abstract and cut to the mechanism, the dim lamp and the radio budget. The scaling law and hardware sections can go to supplementary material. The Frontiers perspective can keep the full arc.

A task the collective must win (occlusion, or a site that needs k ≥ 3 robots) and a BEECLUST arm are the next paper. If this one claims the mechanism rather than the cycle, it does not need them.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 6 | Persistence-over-precision is a real, transferable mechanism and survives held-out seeds, but a lone robot wins both tasks and about half the touch-only gap is local smoothing (my probe), so the one-sentence claim is still framed around a cycle the collective doesn't need. |
| C2 | Clarity and narrative | 6 | Honest, readable prose and a useful scorecard, but the best result is buried after 6 sections in a 22-page, 13-table paper with no mechanism figure, and three stale sentences contradict the new results. |

---

## 4. The Builder (Industry engineer)

*Doesn't care about acceptance; asks whether it will work in the real world, and where it could pay off.*

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about whether this can be built and work in a real room, not whether it passes academic review. I build small robots, firmware and cheap sensor boards. I checked what I could count or run and skipped the math I couldn't follow. Scratch files are in `/tmp/scratch3-builder/`.*

### Summary

The robot is unchanged from last round: a 200 mm mecanum puck with four N20s, a Velostat bumper ring read through a mux, an ESP32-S3 and an LED ring. The decentralized build adds a BNO085, two INMP441 mics, a piezo, four phototransistors and a floor sensor, for $121 (camera-assisted) or $164 (decentralized) (`hardware/bom.csv`). In simulation the swarm runs a *Dictyostelium* life cycle, steering on maps that each robot builds from contact lists gossiped between touching robots.

This round did the one big thing I asked for. My "all hardware stresses at once" condition is now committed and pre-registered (`experiments/jobs.mjs:155–156`, `PREREG_iter03.md:15`), and the paper reports it for own maps *and* for touch-only steering (`tab_radio.tex`, `slugbot.tex:408`). Under all the stresses together the cycle loses about 20 points, but the maps keep their 16–19 point lead over touch alone. That answers my main question from last round, and in the project's favour. The radio is also now run at every swarm size, with the honest result "−4 to −9 points, equivalent only at N = 50".

Everything on the physical side is where it was a round ago:
- No bench measurement.
- No pairing protocol.
- No spatial compass model.
- Same v1 diagrams.

So I ran my two outstanding worries through the sim myself: a position-dependent compass, and broadcast frame size. Both came out in the project's favour (W2, W4). The sim's hardware realism is now good. The path to a build has not moved in five iterations.

### Strengths

1. **The combined-stress result is in the paper, and it's the right one to have.** "All stresses" culminates 32% / 37% at N = 20 / 50 (Δ −18.8, −20.0 vs. default). Touch-only under the same stresses culminates 16% / 19% (Δ −16.2, −18.5 vs. own maps, CIs clear of zero; `paper/generated/tab_radio.tex`). For a hardware team this is the most useful number in the repo: bad hardware costs a fifth of the swarm, but the map is still worth building. The text says "the cycle itself degrades" (`slugbot.tex:408`) instead of hiding it.
2. **Broadcast radio is run at every N and reported straight.** The abstract now says the 1 Hz broadcast costs 4 to 9 points (`slugbot.tex:52`). The pre-registration table marks the equivalence prediction "mostly failed" (`slugbot.tex:388`). The mechanism ordering holds under broadcast at N = 50 (`tab_radio.tex`, bottom block). I trust a paper more when it reports its own misses.
3. **Slug-phase airtime is now instrumented** (`bytesSlug`, `experiments/jobs.mjs:205`), and the paper admits the 11 B/s figure is a whole-run average (`slugbot.tex:406`).
4. **The channel models stayed honest.** These are the right failure modes to have in a sim:
   - Deaf while driving, and deaf while a touching neighbour drives (`sims/v4-relay-cycle.html:391`).
   - Pairing that persists per contact and misnames a nearby robot (`:384–388`).
   - Messages addressed to the paired ID (`:442–443`).
   - A finite-range, quantized lamp (`:402`).
   - Braked pushability in the collision solver (`:448`).
5. **It reproduces.** My modified sim with the new feature switched off reproduces the committed default at N = 20, seed 11, exactly (culminated 0.40, success false).

### Weaknesses

1. **[major] Still zero bench data, five iterations in.** `RESPONSE.md` S1: "Not done. There is no hardware." These are all still guesses:
   - `deaf` = 0.3 r/s, `wlisten` = 1.5 s, `hear` = 15 r, `bnoise` = 10°
   - `tthr`, `tnoise`, `brake`
   - pairing error and compass bias

   The paper's own Table 7 shows the cycle hinges on the hearing numbers: without listening pauses, 1/20 succeed at N = 20 (`tab_robust.tex`, "Deaf, no listening pauses"). The $30, one-afternoon mic-next-to-motors test I asked for last round is still the cheapest way to raise B2, and the Postdoc's plan said so (`iter_02/06-postdoc-meta.md:113`). I'm not asking for a swarm. I'm asking for one CSV from one robot.
2. **[minor] The spatially varying compass is untested in the repo. I tested it, and it is not the showstopper I feared.** In the sim, each robot gets one fixed bias plus a random walk (`:376`, `:409`). Indoors, heading error depends on *where* the robot is: rebar, steel furniture, cable trays. That was my top compass worry last round, and the Postdoc's S2 asked for it. `RESPONSE.md` S2 says "Not done". So I added a smooth random heading-error field to a scratch copy of the sim:
   - six sinusoids with wavelengths of 1–4 m, s.d. 15°;
   - deterministic per seed, drawn from its own RNG so the runs stay paired with the committed defaults;
   - it is applied to the compass the robot reads, to every bearing it measures, and to the frame its motion is commanded in.

   Paired against committed `cycle_robust.json` `default`:

   | N | Seeds | Success (field vs. default) | Culminated | Δ paired (95% CI) |
   |---|---|---|---|---|
   | 20 | 20 | 13/20 vs. 12/20 | 50% vs. 51% | −0.8 ± 13.4 |
   | 50 | 10 | 7/10 vs. 8/10 | 58% vs. 60% | −2.0 ± 12.7 |

   I found no measurable cost. That is plausible: neighbours 0.2 m apart see nearly the same error when the field varies over metres, so the *relative* bearings that build a map stay consistent. The CIs are wide (the 90% CI at N = 20 is not inside ±10), and I tested one field scale only. I did not test field structure at the robot's own scale, such as heading error from its own motor magnets that changes with PWM current. Still, this is good news, and the authors should commit it as a Table 7 row (alone and inside `combo`) rather than leave "could cost more" (`slugbot.tex:452`) unquantified.
3. **[major] Contact pairing is still free, instant and unspecified.** In the sim, pairing happens at contact onset in zero time, with no radio traffic (`:384–389`). Last round I measured about 1 contact onset per robot per second at N = 20. That is as many pairing events as gossip frames. DESIGN.md still describes the scheme in one table cell: "I felt contact on sector k at time t" (`hardware/DESIGN.md:164`). Three things are still missing:
   - a protocol (onset timestamp plus opposite compass sector, at the least);
   - its message cost in the airtime figure;
   - a rule for re-confirming a long contact after a dropped frame.

   The tolerance result is good: 15% pairing error is equivalent at N = 50. But that tells me what error rate to aim for. It doesn't tell me how to get there.
4. **[minor] The airtime the paper quotes is the quiet-time number. Frame size turns out fine.** The abstract quotes "about 11 bytes/s per robot" (`slugbot.tex:52`). That is the 600 s average at N = 50, and robots spend much of that time alone. The committed `bytesSlug` field gives the slug-phase rate under broadcast: mean 79 B/s per robot at N = 35 and 83 B/s at N = 80, with run maxima up to 173 B/s (my summary of `cycle_robust.json`). Slug-phase numbers are missing for the `bcast` rows at N = 20 and 50, which predate the metric (`RESPONSE.md` S6). I logged every broadcast frame in one `bcast` N = 50 run (seed 11, `frames.mjs`):
   - In the slug phase a robot sends 0.96 frames/s.
   - Frame payloads: median 33 B, p99 139 B, maximum 161 B.
   - No frame exceeded the 250-byte ESP-NOW cap (v1 protocol, from memory).

   So the radio budget really is fine at N = 50. But the paper should say it the way firmware engineers budget: frames/s and maximum frame bytes, plus the roughly 2× header and PHY overhead that `m.bytes += 7+3*links` (`:213`) leaves out. One run is not a distribution, and a robot joining an 80-robot slug may send bigger first frames.
5. **[minor] "Hardware-honest" survives once.** It's at `slugbot.tex:100`, while Sec. 9 and the Table 7 caption say "hardware-motivated" and "best guesses … not measurements" (`:412`, `:452`). `RESPONSE.md` M1(g) says this was changed.
6. **[minor] The diagrams are still from v1, with the old mux pins.** See the DESIGN.md captions and paper Fig. 6 (`slugbot.tex:441–446`). This is the fourth round I've flagged it. DESIGN.md still cites the pairing-error figure as "Fig. 4 of the paper" (`DESIGN.md:167`), but `fig:maps` is the third figure in the source (`slugbot.tex:271`).
7. **[minor] The mechanics are thin for a robot that's supposed to push.** DESIGN.md gives no robot mass, wheel–floor friction or N20 stall torque. The sim's pushability is isotropic, one scalar `brake` (`:448`). But a braked mecanum platform's resistance depends on direction, and so does whether the 50:1 N20s back-drive. Fine for a perspective. It matters once anyone claims "pushing power" as the collective's advantage (`slugbot.tex:452`).
8. **[minor] Assembly still won't scale.** It's hand-wired protoboard with no carrier PCB (DESIGN.md "Wiring (no custom PCB)"). That's fine for three robots and a soldering marathon for twenty.

### Requests for the next version

1. **One measured number.** Mic-next-to-motors detection rate at 0.5 / 1 / 1.5 m with 0, 1 and 2 touching N20s running. Put it in DESIGN.md and feed it back into `deaf` / `wlisten`.
2. **A spatial compass-field condition** in `CONDS`, alone and inside `combo`, at N = 20 and 50 with 20 seeds. Add a bench task: drive one BNO085 on a cart over the arena floor with the motors running and log heading error against the overhead camera.
3. **A pairing protocol section** in DESIGN.md, with message format, matching rule, ambiguity handling and re-pairing. Count its frames in the airtime figure.
4. **Report airtime as frames/s and max frame bytes** during the slug phase, and rerun `bcast` N = 20 / 50 so `bytesSlug` exists for every size.
5. Fix `:100`, redraw the two diagrams, and fix the "Fig. 4" reference.

### Questions for the authors

1. Under a position-dependent heading error, do own maps still beat touch-only? My runs didn't include that arm.
2. At N = 80 and beyond, what is the largest broadcast frame? Is there a fragmentation rule if it ever passes 250 bytes?
3. What is the robot's mass, and has anyone estimated whether four 50:1 N20s can shove a braked neighbour at the sim's `push` = 0.5?

### Will it fly?

| Component | Verdict | Why |
|---|---|---|
| Chassis, N20s, mecanum, DRV8833 | Yes | 0.75 m/s top speed against 0.16 m/s in the sim. Wheel wear and pushability are unmeasured; budget spare rollers. |
| Velostat ring | Probably | Baseline tracking and hysteresis are planned, with a microswitch fallback ($3.20) in the BOM. |
| Power | Yes | A cycle culminates in about 2–3 min. My arithmetic on the DESIGN.md loads gives ~1.4 h light, ~45–50 min pushing. Protection board required. |
| ESP-NOW broadcast | **Yes** | 0.96 frames/s per slug robot, max payload 161 B at N = 50 (my run, W4). Fine for one channel. |
| Contact pairing | Risky | About 1 event/s per robot with no protocol (W3). Tolerance to errors is good. |
| Mics + buzzer relay | Plausible, unmeasured | Everything rides on the 30 mm/s deaf threshold and 1.5 s pauses. |
| BNO085 compass | Plausible (up from "doubtful") | A 15° room-scale field costs nothing measurable in my runs (W2). Self-interference from motors 6 cm away is untested. Survey the floor before committing. |
| Phototransistor lamp | OK to ~3 m | Short noisy lamp: −13 points at N = 50. |
| Everything at once | **Works, degraded** | 32–37% culminate. Maps still beat touch by 16–19 points. (Last round: "not yet".) |
| Camera oracle | ≤ 10 robots | 9 m² arena (DESIGN.md "Floor area"). |
| Hand-wired boards | ≤ 5 robots | Needs a carrier PCB. |

**Bottom line.** A 3–10 robot camera-assisted demo of the touch rules (build plan steps 1–4) can be built from this BOM today, and I'd fund it. The decentralized cycle now survives realistic radio, deafness, pairing error and a bad lamp together in sim, which is real progress. My own compass and frame-size checks came out clean. What stops me from funding the decentralized build is that nobody has yet listened to a click next to a running N20, and nobody has written down how two robots agree they are touching.

### Where this could make money or make noise

1. **Museum or science-centre exhibit (best bet, unchanged).** Starve, pulse, stream, crawl to the light, burst into spores, in about 2–3 minutes. Run it camera-assisted under a controlled lamp with no magnetometer. Missing pieces: auto-docking chargers, kid-proof bumpers, a fixed-length "show mode", and 50 mm-radius robots so 20 fit on about 5 m².
2. **Swarm-robotics teaching kit.** The sandboxed `makeBrain()` plus the contract test is a ready-made "write it in the browser, flash it to the robot" loop. Missing pieces: the C++ port with observation replay (DESIGN.md "Firmware"), a carrier PCB, and a $60–80 variant with microswitch bumpers and no BNO085.
3. **Infrastructure-free cohesion for packed robots (long shot).** The transferable result: a body center that doesn't jump when contacts flicker, whether from remembered membership or plain smoothing, holds a packed group together without positions (`tab_mech`, `oraclelp` vs. `oracleposc`). That idea fits warehouse tote robots in a jam, or modular robots in rubble. The missing piece is still a task the collective wins. Pushing is the obvious one, and it needs the mechanics in W7.

### Small additions with big payoff

1. **The mic recording** (Request 1). It takes one afternoon and raises B2 more than anything else could.
2. **Commit the compass-field row** (W2). My scratch patch is about 10 lines in `step()` / `observe()`, and the field draws from its own RNG, so committed seeds stay paired. It turns a stated fear into a reassuring number.
3. **Keep the gyro plus shared optical heading reference as the documented fallback** (one IR beacon on a wall that each robot bearings off at boot), in case the motor-magnet test goes badly.
4. **A modulated IR beacon as the lamp** (38 kHz with TSOP-style receivers, from memory). It is immune to room light and turns lamp range into a spec. The lamp stress is the largest single row in the combined loss.
5. **A carrier PCB** for the DevKit, two DRV8833s, the mux, the expander and the buck.

*Commands run (about 15 min of compute on a heavily shared machine):*
- Copied the repo to `/tmp/scratch3-builder/repo`.
- Patched `sims/v4-relay-cycle.html` with `FIELD(x,y)` (parameters `yfa` for the s.d. in degrees and `yfs` for the seed) and replaced `u.yb` with `u.ybe = u.yb + FIELD` in `observe()` and in motion.
- `node one.mjs <N> <seed> f15` for seeds 11–220 step 11 at N = 20 and 11–110 at N = 50. Results are in `field.jsonl`, paired against committed `cycle_robust.json` `default`.
- `frames.mjs` logged per-step broadcast frame sizes for one `bcast` run.
- Summarized `bytesSlug` from `cycle_robust.json`.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 7 | Combined-stress and all-N broadcast runs are in, and channels are honest (my compass-field and frame-size checks pass). Pairing is still free and instant, there are no pushing mechanics, and airtime is quoted as a quiet-time byte average. |
| B2 | Path to a physical build | 5 | The BOM, power and pin plan are coherent and a camera-assisted demo is buildable, but after five iterations there is no bench number, no pairing protocol, the diagrams are still v1, and there is no carrier PCB. |

---

## 5. The Naturalist (Subject-matter expert (Dictyostelium biologist))

*Checks fidelity to the real slime mold and suggests biology worth borrowing.*

**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Minor revision · **Confidence:** 4 / 5 (high on the organism; I checked the robotics only where it touches the biology)

### Summary
*Bare `:NNN` references are lines of `sims/v4-relay-cycle.html`; paper lines are `slugbot.tex:NNN`. Scratch scripts are in `/tmp/scratch3-naturalist/`.*

The swarm feeds, starves, relays clicks as an excitable medium, streams into mounds, migrates as slugs toward a lamp, culminates, and leaves a stalk while the spores scatter. This round answers most of my iteration-02 requests.
- **Stalk share.** The realized share is now reported: 7% of dispersing robots, and no stalk in 24% of runs (`slugbot.tex:190`, Table 3 row at `:214`). I re-derived it from `cycle_held.json`: 38 runs with dispersal, mean 7.0%, 9 of 38 with no stalk.
- **Pacemaker wording.** Line 79 now says correctly that real centers win by firing faster and that this model's centers win by firing first.
- **Dim-lamp controls.** The pooled light reading now has two controls that could have failed and did not. Each robot steering on its own temporal gradient reaches 29%, against 52% for the plane fit (−22.6, CI −31.1 to −14.2). A fit to shuffled levels reaches 12%.
- **Feeding.** There is a richer feeding arm, and the paper states plainly what it does not test.

Of all the bio-inspired swarm papers I have read, this one is still the most honest about where it departs from the organism.

What remains for a biologist:
- **The double-gradient arm is confounded by sensor saturation.** For more than half the arena it is a flat plateau, not a steeper slope, so the "not monotone" steepness verdict cannot be read as written (W1).
- **The richer feeding arm still does not test starvation as the trigger.** My probe shows something the authors have not noticed: aggregation starts on the far side of the arena while food is still present, which happens on a real lawn too (W2).
- **Stalk and spores still have no job** (W3).
- **A few loose phrases remain** (W4–W6).

### Strengths
- **The pooled-gradient result now stands, and it is the right analogue.** A migrating slug compares light *spatially, across its body*. It does not compare over time, cell by cell (the lens effect; from memory, Francis and Poff). The plane fit across the map is therefore closer to how the real slug senses light than the `dimind` control is, and the paper now shows that the spatial version wins inside the body (`tab_dim`, `slugbot.tex:359`). I asked for this test last round. It was pre-registered (`PREREG_iter03.md`, "Dim lamp") and it held.
- **The refractory period still has a measured job.** It costs −24.3 points without it, and slug onset is delayed from 90 s to 180 s (`tab_mech`). This is the organism's own reason for outward-only waves (Tomchik and Devreotes, cited).
- **Table 3 remains an honest ledger, now with a measured number in it.** Ten rows say "no" or "partly". The stalk row now gives the realized 7%, not the parameter. "Fastest pacemaker wins → no" now agrees with the related-work text (`:79`, `:203`).
- **The limitations now state the biological departures in the authors' own words** (`slugbot.tex:452`): the slug is the wrong way round, interior robots brake, signalling stops at slug onset, and the stalk ratio is not regulated. The feeding limitation was fixed rather than deleted ("the two feeding rows … are the only ones that include feeding").
- **Stop-and-listen is still an accidental fidelity, and a good one.** Aggregating amoebae also move in pulses, one burst of directed movement per passing wave (from memory, the time-lapse work of the 1970s). The paper says so modestly (`slugbot.tex:162`).

### Weaknesses
1. **[major] The "double gradient" is a plateau over half the arena, so the steepness axis is confounded (N2).** In dim-lamp mode the reading is `min(0.75, lgain·0.75·(1−ld/AW) + offset)`, quantized to eighths (`:400`).
   - At `lgain = 2` the first term reaches the 0.75 ceiling for every robot within AW/2 of the lamp.
   - I computed the saturated share of the arena area directly (`python3` over the arena geometry from `:373–377`): 58% at N = 20 and 53% at N = 50, against 0% at gains 0.5 and 1.
   - So the "double gradient" is steeper far from the lamp and has *no gradient at all* over the final approach. Only the 5 r lit disc stands out from the plateau there.
   - Both arms lose the signal in that zone. That is the simplest explanation for why "doubling narrows the lead too" (`slugbot.tex:361`, Table `tab:prereg` row "held, not monotone").

   The paper offers an untested explanation (robots waiting for the mound to settle) and does not mention saturation. Biologically this is the familiar problem of a fluence–response curve that saturates: a slug in light bright enough to saturate its photoreceptors also loses its bearing. As an experiment it is not a steeper gradient.

   **Fix:** raise the ceiling with the gain, or make the slope steeper without clipping. Then rerun `dimhi`, `dimindhi` and `dimphotohi`, or relabel the arm "steep far, saturated near."

   A second, smaller point: the iteration-02 plan asked for `ltau` to be matched to the time a robot takes to cross one level. It was left at 20 s for every gain (`jobs.mjs:152–153`). Note what happens on the half gradient: a lone robot at 1.6 r/s needs about 11–18 s to cross a level of 18–28 r, which is about `ltau`. That is the one arm where the lone robot's lead shrank (+19.4 against +26.9). This supports the idea that the body's advantage appears when sensor drift is as fast as a single robot's travel. It deserves a sentence and a targeted arm.

2. **[major → minor this round] The feeding arm still exercises feeding only weakly, but it shows something real that is not reported (N1/N2).** I ran `feed` (6 patches, `eat: 4`) and `food` (3 patches) at N = 20 and 50, seeds 11–14, for 200 s (`feedprobe.mjs`):
   - In `feed`, 10–21 robots of 50, and 10–15 of 20, ever ate. The food lasted 75–163 s.
   - In every one of the 16 runs, the **first pacemaker was a robot that had never eaten**. It fired at 29–42 s, and it sat on the lamp side of the arena (x/AW from −0.06 to 0.43; food spawns only at x < 0, `:371`).

   Aggregation therefore starts in the starved region *while food remains elsewhere*. On a lawn of bacteria the same thing happens: cells clear the lawn from where it was seeded, and aggregation centres form in the cleared zone behind the feeding front while cells at the edge are still eating (from memory, but standard plaque biology). The paper's sentence ("robots that never reach a patch starve on schedule", `:319`) is true, but it presents as a nuisance something that is a fair likeness of the organism.

   Report it: give where and when the first pacemaker appears relative to the remaining food, and what share of the fed robots join a slug at all.

3. **[minor] Stalk and spores remain decorative (N2).** The 7% realized share is now reported honestly. Still, no endpoint depends on the stalk/spore split, the 20 s stalk time or the 12 r spread, and the paper does not say this anywhere. One sentence in the limitations would do it. Borrow #3 would give them a job.

4. **[minor] Table 3 still says "Phototaxis away from food"** (`slugbot.tex:211`). I flagged this last round. Slugs migrate *toward light and heat*. That this carries them away from the depleted feeding zone is a consequence, not the mechanism. The paper's own prose at `:188` gets it right, so the table row should say "Slug phototaxis (and thermotaxis)."

5. **[minor] The time compression is never stated.** The appendix gives the 25 s hunger threshold (`:501`) without saying that it is about four relay periods. In the organism, competence takes several hours of starvation, during which the cells pass through many weak spontaneous pulses and up-regulate the relay machinery. One parenthesis would do. "Starvation triggers development → yes" (`:201`) also overstates the case while W2's probe shows that the trigger is starvation of the never-fed robots on schedule, not exhaustion of food.

6. **[minor] Two sentences left over from earlier versions misdescribe what was measured.**
   - The abstract still says the map is "built by each robot from physical contact alone" (`:52`), although the response (M1e) says this was removed and the maps use compass bearings.
   - Contribution 3 still says the body "does sense the gradient collectively" (`:69`), the phrasing M1(h) replaced in `:359`.

   Neither is a biology error. Both state the mechanism more strongly than the data show, and both should be fixed.

### Requests for the next version
1. Remove the saturation from the double-gradient arm, or relabel it, and rerun the three `hi` arms (W1). Add one arm with `ltau` matched to the crossing time at each gain.
2. Report, from the existing `feed` runs, where the first pacemaker sits relative to the remaining food, the share of robots that ate, and the share of fed robots that end up in a slug (W2).
3. Fix Table 3 row `:211`, add the time-compression note to `:501`, and change `:201` to "partly" (W4–W5).
4. Fix `:52` and `:69` (W6), and add one sentence saying that the stalk and spores are not yet measured against any endpoint (W3).

### Questions for the authors
1. With the plateau removed, does the double-gradient lead still shrink? If it does, your mound-settling explanation becomes worth testing. If it does not, the steepness verdict becomes monotone, as pre-registered.
2. In `feed`, do robots that ate late ever catch the first aggregation, or do they form a second, later wave of mounds? The organism does both, depending on distance.
3. Last round's Q2 is unanswered: at refractory 0 s, do waves reverberate, or do robots lose their bearing? A per-robot pulse count would tell.

### What *Dictyostelium* actually does
| Real mechanism | What the work does | Accurate? | Missing |
| --- | --- | --- | --- |
| Starvation (hours) makes cells competent; relay machinery ramps up | Hunger 25 s → competent (`:223`) | Yes, time heavily compressed (unstated) | Say so (W5) |
| Aggregation starts in cleared zones while the feeding front still eats | First pacemaker is a never-fed robot far from the remaining food (my probe) | **Yes, unreported** | Report it (W2) |
| Fed cells return to growth | A stage-1 robot that senses food reverts (`:228`) | Yes | — |
| Density-gated onset of collective firing (Gregor 2010); conditioned-medium factor (from memory) | Any lone competent robot fires after 12–36 s | No | Quorum (Borrow #4) |
| cAMP relay with delay and refractory period; outward waves | 0.3 s delay, 4 s refractory | Yes, ablated (−24 pts) | — |
| Adaptation: cells ignore the back of the wave | Bearing only from the accepted pulse | Yes | — |
| Higher-frequency centres capture territory | Fixed 6 s period; first wins | No, now named consistently | Frequency competition (Borrow #5) |
| Cells move in steps, one per wave | Move 4 s, then listen | Yes in pattern, different cause | — |
| Many territories, many fruiting bodies | 1–4 slugs per run | Yes | — |
| Fates biased early (nutrition, cell-cycle phase), sorted in the mound (from memory) | Role chosen at culmination by own-map position | No, named | Borrow #3 |
| Prestalk ≈ 20–25%, regulated (from memory) | Realized 7%, none in 24% of runs | No, **now reported honestly** | Regulation (Borrow #3) |
| Tip acts as organizer: it keeps pulsing and leads | Signalling stops; every robot steers on its own map | No, named | Borrow #2 |
| Slug narrow at the tip; all cells crawl | Wide head; interior robots brake | No, named | — |
| Slug phototaxis is a *spatial* comparison across the body (lens; from memory) | Dim lamp: plane fit across the map beats per-robot temporal steering | **Yes, a good analogue** | Steepness arm confounded (W1) |
| Photoreceptor response saturates in bright light | Dim-lamp reading clips at 0.75 | Unintended, and it confounds `dimhi` | Fix (W1) |
| Overhead light, low humidity, ammonia loss → culminate (from memory) | 20% of the map lit → culminate | Partly, fair | — |
| Stalk cells die to lift the spores | Front robots hold 20 s, then lie dormant | No, named | A job (Borrow #1) |
| Spores germinate on food | Dormant until food is sensed | Yes | Never exercised |

### Borrow these next
Ranked by how much each could help with the paper's own main open problem, a task the collective must win (`slugbot.tex:461`).

1. **Lift the spores: a goal one robot cannot reach.** The organism is collective for the sake of the fruiting body. Stalk cells die so that spores sit high enough to be carried off by passing animals. The literal robotic analogue is a site that "counts" only while *k* robots hold it at once, or a step or payload that needs several robots pushing together. The stalk robots would be the ones that hold it. This gives the stalk its first measured job (W3), and it is the fairest benchmark for a slug against a lone robot. It is still the most valuable experiment left.
2. **The tip as organizer.** In the real slug the anterior prestalk tip keeps emitting cAMP pulses. Grafted tips can induce a secondary axis (from memory, Raper's and later grafting work), and the pulses keep stragglers following. The translation: robots in the front of their map keep clicking during migration, and stage-1 robots that hear them stream to the slug rather than founding a new mound. This targets two of the paper's own numbers: the third of the swarm that never joins, and the 1–4 slugs per run. Prediction: higher joined share, fewer slugs at N = 80.
3. **Fates chosen early and regulated, with feeding history as the bias.** Fate in *Dictyostelium* is biased by the cell's state at starvation (nutritional history and cell-cycle phase; from memory) and then corrected by sorting and regulation; cut slugs restore their proportions. The translation:
   - Assign roles at slug onset.
   - Bias each robot by its own food history. Robots that starved earliest would take prestalk, which in my probe means the never-fed pacemaker side.
   - Gossip roles in map entries, and convert robots at the boundary when the share in a robot's map departs from 20%.

   This fixes the 7% and the runs with no stalk. It is also the cheapest way to give the feeding stage a function in the outcome (W2, W3).
4. **A quorum before anyone may become a pacemaker.** Starving cells secrete a density factor, and collective firing switches on only above a threshold density (Gregor et al., already cited). The translation: a robot may fire spontaneously only after it has heard or touched *k* distinct starving robots within a window. Prediction: fewer isolated centres and larger first bodies.
5. **Frequency competition between centres.** Real centres compete by period, and the faster one entrains the slower because its waves arrive first, every cycle. The translation: a pacemaker's period shortens with how long it has been firing, or with how many relays it hears back, so an established centre out-paces a newcomer. This would let the open question "can a faster center reliably win?" (`:459`) be tested directly.
6. **The slug as a lens: steer by differential thrust (carried over).** A real slug needs no bearing and fits no plane. More light reaches the cells on the far flank, and the body turns. The translation: each edge robot scales its crawl by its own *local* level, inverted, so that the body yaws toward the light with no map geometry at all. It is cheap to add next to `dim`. It would test whether the body can *be* the sensor rather than *compute* it, and it pairs naturally with an unsaturated steepness sweep.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Stages and triggers come in the organism's order, and departures are named, including a realized stalk share. Fates are set late, the tip neither signals nor leads, pacemakers do not compete by frequency, and a few table rows still overstate the match. |
| N2 | Biology used for function | 7 | The refractory period, the relay and spatially pooled light sensing are each tested against controls that could have failed, and they help. The steepness axis is confounded by saturation, and the stalk, spores and feeding still change no measured endpoint. |

---

## 6. The Postdoc (Meta-reviewer)

*Reviews the reviewers and turns them into a plan that lifts the next version to a serious journal.*

**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

### The short version

Recommendations: one Reject (Reviewer 2), two Major (Advisor, Builder), two Minor (Champion, Naturalist). The authors ran most of last round's plan, pre-registered it, and printed the verdicts that went against them. Every committed number I recomputed matches. On a writable copy I deleted `numbers.tex` and ran `record.mjs` (17 s) then `plot.py`, and `diff -r` against the committed `paper/generated/` and `paper/figures/` came back empty. `test_contract.mjs` prints "all contract checks passed" (1 min 14 s), and `test_determinism.mjs` passes all three rows.

I checked every reviewer probe against its saved output and reran rows of most. All hold. Three findings shape the plan:

1. **The text did not get the fixes the response says it got.** Last round's own M1 done-criterion (`grep -n "only from contact\|second or more\|not part of any reported\|senses collectively\|hardware-honest" paper/slugbot.tex`) still hits `:100`. The rewording dodges the grep at `:52` ("from physical contact alone"), `:69` ("does sense the gradient collectively") and `:93` ("by contact alone"). `:159` still credits membership, and `\iterNo` is still `02` (`:29`).
2. **The headline contrast replicates, but the headline level and the mechanism table do not yet stand on held-out seeds.** Own maps vs touch-only is −33.8 on the original seeds and −32.7 on held-out seeds. Own maps culminate 59% on the tuning seeds and 51% on held-out ones (unpaired drop 8.0 points, z = 2.66). Every effect in `tab_mech` under about 10 points rests on the original seeds only.
3. **The consensus confound in the dim-lamp controls is real in the code, but agreement alone does not explain the result.** I ran the control the Advisor asked for: every slug robot gets one shared random heading per run, so the slug agrees with itself but has no information. On 30 paired runs it culminates 12.5%, against 53.3% for the plane fit (paired +40.8 ± 11.6). The pooled-reading claim survives the confound. The size of the `dim − dimind` gap may still include some coherence.

The paper is now a careful, honestly bounded mechanism study. It still needs a channel pass (occlusion, deafness while turning, pairing) and a task the collective must win before a full-paper venue will take it.

### Where the reviewers agree

- **The response overclaims its text fixes** (Advisor W1, R2 W5, Champion W4, Naturalist W6, Builder W5). Confirmed by grep above. Also: the site still says "body maps built only from contact" and "share nothing but contact … no shared map" (`site/index.html:7`, `:78`), and `AGENTS.md:83` says `oraclelp` "works as well as" `oraclewin`, which the paper's own scorecard calls "not shown".
- **The abstract's airtime is a whole-run average.** It says "about 11 bytes/s per robot" (`\bytesBcastFifty`, `:52`) (Advisor W6, R2 W3, Builder W4). Committed `bytesSlug` under broadcast is 79.4 B/s at N = 35 and 83.0 at N = 80 (maximum 173), and the N = 20 and 50 rows lack the field.
- **The held-out-seed experiment is the round's best work** (Advisor S1, Champion S2), deflated oracle gap (−5.0 → −0.7) included.
- **The lone robot wins both lamps, and the paper says so** (all five).
- **There is still no bench data and no pairing protocol** (Builder W1/W3, R2 W4). RESPONSE says S1 and S2 are "Not done".
- **Structure and multiplicity are unchanged** (Champion W2, Advisor W11, R2 W10). S4 is "Not done", and there is no Holm correction.

### Where they disagree, and who's right

1. **Reject, Major or Minor?** Major. R2's probes are correct but show missing function and missing channels; they refute no stated comparative result. The two Minors underweight the unfixed text and the unreplicated mechanism table, both confirmed.

2. **Is the dim-lamp result sensing or coordination?** The Advisor (W4) and R2 (W8) say the controls confound pooling with heading agreement. The Champion and the Naturalist say pooling works. The code supports the confound. `dimind` draws a per-robot random tumble heading (`v4-relay-cycle.html:265–266`), `dimperm` shuffles independently per robot on each rebuild (`:168`), and `dimnofit` draws a per-robot `rh` (`:144`).

   My agreement-only probe, though, changes the reading. I patched a copy so that `rh` is one shared angle per run, drawn outside the sim RNG. With the flag off, the patch reproduces the committed `dimnofit` row for N = 20, seed 11. Results:

   | Arm (30 pairs) | Culminated |
   | --- | --- |
   | Shared random heading | 12.5% |
   | Plane fit (`dim`) | 53.3%: +40.8 ± 11.6 over the shared heading |
   | Per-robot temporal gradient (`dimind`) | 31.7%: +19.2 ± 9.6 over the shared heading |

   Agreement without information is *worse* than incoherence. **The Champion and the Naturalist are right on the substance, and the Advisor and R2 are right that the paper had not shown it.** The probe is exploratory: 30 runs, not pre-registered.

3. **Is "maps matter" just centroid smoothing?** R2 (W9) says yes. The Champion (W1) says half of it is. The Champion's `nomaplp` rows (`/tmp/scratch3-champion/repo/experiments/results/probe_lp.json`) recompute exactly: 40.5% culminated, +15.6 ± 6.7 over touch-only, −18.2 ± 5.4 against own maps. Rerunning N = 20 seed 11 and N = 50 seed 22 reproduced 0.40 and 0.30. **Both are partly right.** Local smoothing explains about half the headline gap. The maps keep an 18-point advantage with a CI clear of zero over the stronger local control. R2's "not a swarm-robotics finding" does not follow. The Champion's two-layer framing is what the data support. The arm is not yet on held-out seeds.

4. **Are the channels honest?** The Builder's two probes are right: the compass field costs −0.75 ± 13.4 (N = 20) and −2.0 ± 12.7 (N = 50), and `frames.mjs` reran identically (0.96 frames/s in slug, maximum 161 B). R2's two shortcuts are also real:
   - `grep -c occlu` returns 0.
   - Speed is `u.v = hypot(wx,wy) + |a.w|·0.01` (`:439`), so the 60°/s listening turn (`rotw:60`, `:253`) registers about 0.01 r/s against `deaf: 0.3`. A robot turning in place with motors on hears perfectly.

   **R2 is right on these two; the Builder is right on his.**

5. **Held-out seeds: stronger or weaker?** Both. The contrast replicates (Champion); the level and the small effects do not (Advisor). And the seeds were seen before: all 40 held-out `default` rows equal iteration 02's `cycle_robust` rows (Advisor W10, R2 W10).

6. **The steepness axis.** The paper says "held, not monotone" (`:384`). The Naturalist (W1) says the double gradient is saturated. I confirmed it: at `lgain = 2` the reading clips at 0.75 within AW/2 of the lamp, which covers 57.7% of the arena at N = 20 and 53.6% at N = 50. I also find that "halving narrows the lead" is not shown. The paired difference-in-differences of the lone robot's lead, half gradient against default, is −7.5 ± 12.5. **The Naturalist is right, and the verdict should be "not shown".**

### Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes | A, R2 | Confirmed | Writable copy: "all contract checks passed", 73.9 s; determinism 3/3 PASS |
| `plot.py` regenerates `paper/generated/` | A | Confirmed, and stronger | Plain run: identical, with the 3 recording figures skipped and a warning. Clean run (`rm numbers.tex`, `record.mjs`, `plot.py`): generated and figures identical |
| `:52` "contact alone", `:69` "collectively", `:100` "hardware-honest", `:159`, `\iterNo` 02 | A, R2, C, N, B | Confirmed | `sed -n` / grep, as above |
| Held-out drop 56→46, 64→56, 60→54, 55→46; 8.0 points, z ≈ 2.7 | A | Confirmed | Recomputed: 7.95, z = 2.66 |
| Pooled 80-run contrasts −33.3 / −2.9 / −1.4 | A | Confirmed | −33.27 ± 4.23, −2.86 ± 3.06, −1.44 ± 3.17 |
| Broadcast heterogeneity F = 0.27; pooled −6.4 (−10.3 to −2.5) | A | Confirmed | F = 0.267; −6.40 ± 3.92, n = 80 |
| Slug-phase airtime 81/101/85 B/s | A, R2 | Confirmed | `air.out` and `probe.jsonl` match each other and the harness field (`jobs.mjs:183,205`) |
| `dimind`/`dimperm`/`dimnofit` destroy consensus | A, R2 | Confirmed in code, **but not decisive** | My shared-heading arm, above |
| N = 120: 48/45/42/52%, 1/4 succeed, first body 6.7–10%, 5–6 slugs | R2 | Confirmed | `probe.jsonl` (unmodified code) |
| 3 r threshold: 2/40 vs 16/40 | R2 | Confirmed | `tab_thresh.tex` |
| Edge-assumption touch-only −22.0 / −34.8 | R2 | Confirmed | `nomap2.jsonl` vs committed default |
| No occlusion; turning doesn't deafen; `pairerr:0` default; lamp range no-op at N = 20 | R2 | Confirmed | grep; `:439`, `:253`, `:303`; arena geometry gives a farthest point of about 51 r against `lrange` 60 |
| Smoothed touch-only +15.6 / −18.2 | C | Confirmed | Recomputed from `probe_lp.json`; 2 rows reran exactly |
| `oraclelp` 15/40 vs `oraclewin` 23/40; −2.75 ± 5.61 | C | Confirmed | `cycle_mech.json` |
| Fit beats `dimind` by 19–23 across gains | C | Confirmed | 18.8, 22.6, 23.4 |
| Compass field, no cost | B | Confirmed | `field.jsonl` recomputed; the field has s.d. 15° and λ 10–40 r as described |
| 0.96 frames/s, max 161 B | B | Confirmed | Reran `frames.mjs`: identical |
| Combo −18.8/−20.0; touch-only further −16.2/−18.5 | B | Confirmed | Recomputed |
| Double gradient saturated over 58% / 53% of arena | N | Confirmed | Own geometry script: 57.7% / 53.6% |
| `feed`: first pacemaker never ate, sits lamp-side | N | Confirmed | Reran `feedprobe.mjs`: 16/16 pacemakers ate 0 s, x/AW −0.06 to 0.43 |
| Stalk 7.0%, 9/38 with none | N | Confirmed | `cycle_held.json` |
| `:211` "Phototaxis away from food" | N | Confirmed | `slugbot.tex:211` |

### Does the response hold up

- **M1. Partly.**
  - Holds: (a) the seed-count assertion runs; (b) the feeding sentence; (c) the lifetime wording; (i) stalk share; (j) `CITATION.cff` 3.0; `:79`.
  - Does not hold: (e) `:52`, `:93` and the site; (f) `:159`; (g) `:100`; (h) `:69`. (d) is reworded, but it reads an N trend that F = 0.27 does not support.
  - The abstract's "about twice as often" still uses the coin-flip `dimnofit` control, not `dimind`.
- **M2. Holds numerically:** 51.8 vs 29.2, −22.6 ± 8.5; `dimperm` 11.8. The consensus objection is answered by my probe, not by the paper. The steepness axis is confounded.
- **M3. Holds:** −5.5/−7.1/−4.1/−8.9; 90% CI inside ±10 only at N = 50 (−9.0 to +0.8); combo and ordering as stated.
- **M4. Not done.** Honestly reported.
- **M5. Holds,** with the caveat that the held-out seeds had been inspected before.
- **M6. Holds as a result** (−2.8 ± 5.6). The prose at `:68` and `:467` and `AGENTS.md:83` reads it as equivalence.
- **M7. Partial.** Turgut, Beal and Gilpin 2012 are in `refs.bib`. Bjerknes et al. is still missing.
- **S1, S2, S4 not done; S3 partial** (t quantiles, `plot.py:40`; no Holm/CMH); **S5 done** (−6.0, CI −12.4 to +0.3); **S6 partial.**
- **Pre-registration verdicts:**
  - Accurate: held-out ">20" (CI −38.3 to −27.1), held-out oracle within ±10, `dimind`/`dimperm`, broadcast "mostly failed", broadcast ordering, `oraclelp` "not shown".
  - Combo ">10" holds at N = 50 (CI −23.8 to −13.2). At N = 20 it holds on the point estimate only (CI lower edge 4.2), so the verdict should say so.
  - Steepness "held, not monotone" should be **"not shown"** (lo diff-in-diff −7.5 ± 12.5; hi arm saturated).
  - Commit d6915a7 cannot be checked, because the snapshot has no `.git`.

### What to ignore (for now)

- R2's MAC/collision model: at 0.96 frames/s and ≤161 B, one ESP-NOW channel is not the bottleneck.
- R2's "tautological secondary endpoint" as grounds to reject: the primary endpoint already shows the lone robot winning. One sentence on `tab_thresh` suffices.
- Builder: museum, kit, carrier PCB, pushing mechanics (until a pushing task exists).
- Naturalist Borrows 2–6 as new mechanisms. Borrow 1 is the task item below.

### The revision plan

#### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | **Truth pass enforced by a script.** Fix `:52`, `:69`, `:93`, `:100`, `:159`, `:467` ("steering without them"; smoothing applies to the touching body, not `posc`), `:211`, `:201` ("partly"), `\iterNo` (and an iteration-03 entry in Appendix C), `site/index.html:7,78,104`, `AGENTS.md` idea paragraph and `:83`. Abstract: compare against `dimind`, not `dimnofit`. Add `tools/check_claims.py` to CI with the banned-phrase list and a check that each RESPONSE "Done" phrase is absent | S (3 h) | A1, C2, P1 | CI fails on any listed phrase; RESPONSE claims nothing it cannot grep |
| M2 | **Replicate `tab_mech` on held-out seeds, pre-registered.** `ttl1`, `ttl8`, `oraclelp`, `oracleposc`, `oracleposf` and `refr0` on 121–220 at 4 N (240 runs). Lead the abstract with pooled 80-run contrasts (−33.3, CI −37.5 to −29.0) and report 59% only as the tuning-seed figure. Say the held-out seeds were inspected before | M (about 1.5 h on 4 cores) | A1, A2, C1 | `tab_mech` has a held-out column; claims under 10 points that fail to replicate are dropped |
| M3 | **Two-layer control.** Commit the Champion's `nomaplp` (≈10 lines, `:270`), pre-register, and run it on held-out seeds at 4 N | S (about 20 min) | C1, R2, A2 | The abstract states "local smoothing recovers X; maps a further Y" with paired CIs |
| M4 | **Close the channel shortcuts.** (a) Lamp occlusion by robot bodies. (b) Deafness driven by wheel speed including rotation (replace `|w|·0.01`). (c) Pairing error from simultaneous onsets (coincidence ambiguity), and a non-zero default in a "realistic" headline row. Rerun `default`, `photo`, `nomap` and `combo` at N = 20 and 50, 20 seeds | M–L (1 day + 2 h compute) | R1, B1 | Table 7 has the rows; the lone-vs-collective paired CI with occlusion is in the abstract |
| M5 | **A pre-registered task one robot cannot do**, after M4: an occluded site or a k ≥ 3 hold site (Naturalist Borrow 1), against fully lone, BEECLUST and `nomaplp` arms, N = 50 and 80 | L | C1, R2, N2, R1 | A paired CI against the best lone baseline is reported either way |
| M6 | **Radio in build units.** Rerun `bcast` at N = 20 and 50 so `bytesSlug` exists at every N. Commit the Builder's frame logger. The abstract quotes slug-phase B/s, frames/s and maximum frame bytes, and the pooled broadcast effect (−6.4, CI −10.3 to −2.5) instead of "4 to 9 points depending on swarm size" | S (about 30 min) | A1, B1, R1 | No whole-run average appears in the abstract or conclusion |
| M7 | **Dim-lamp repairs.** (a) Pre-register and commit the shared-heading control (my 30-run probe: 12.5% vs 53.3%). (b) Remove saturation from `lgain = 2` (scale the 0.75 ceiling) and rerun the three `hi` arms. (c) Set the steepness verdict to "not shown" | S–M (about 1 h) | A2, N2, R1 | `tab_dim` has an agreement-only row; the scorecard is updated |
| M8 | **Positioning.** Add Bjerknes et al. (emergent taxis) with a proceedings URL if no DOI exists, and contact-mediated modular-robot messaging (for example digital hormones), each checked. State the two-layer delta in "What is new" | S | R2 | Each is cited and differentiated in one sentence |

#### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | Re-lead on the mechanism: a forest plot of paired Δ (oracle ladder, held-out, `nomaplp`, broadcast, combo, dim controls) as the first results figure; Sec. 4 "Lessons" and the per-N success figure to an appendix | M | C2, C1 | The first results figure is the forest plot |
| S2 | Pairing-protocol section in DESIGN.md (message, matching rule, ambiguity, re-pair) with its frames counted in airtime. Commit the Builder's compass-field condition (`yfa`/`yfs`) alone and inside `combo`. Fix "Fig. 4" (`DESIGN.md:167`) and redraw the v1 diagrams | M | B2, B1 | A DESIGN.md section and a Table 7 row |
| S3 | **Human-only:** the $30 mic-next-to-running-N20 test (Builder Request 1). B2 cannot rise past 5 without one measured number | M (one afternoon) | B2 | A CSV in `hardware/` |
| S4 | Holm across the pre-registered family; a CMH or stratified estimate for the three headline contrasts; drop the vacuous +0 ± 0 row from the "11 of 32" count; state the verdict rule (CI or point estimate) | S | A2 | A column in the scorecard |
| S5 | Feeding: report from the existing `feed` runs that the first pacemaker is a never-fed robot on the lamp side while food remains, plus the share of fed robots that join a slug. Add the time-compression note at `:501` and one sentence that stalk and spores change no endpoint | S | N1, N2 | One paragraph and a table row |
| S6 | Slug-size distribution at N = 80 and 120 (R2's fragmentation), as a reported limitation | S (10 min) | R1, C1 | One figure or table |

#### Nice

- **N1.** Pre-registered N = 200 `photo` vs own maps prediction. Effort S–M.
- **N2.** Lens / differential-thrust arm next to `dim` (Naturalist Borrow 6). Effort S.
- **N3.** A signalling slug tip to recruit stragglers (Borrow 2). Effort M.
- **N4.** `ltau` matched to the time to cross one level, per gain. Effort S.

### Reframing the story

**One-sentence claim.** *"A deforming contact collective needs a body estimate that persists through flickering contact: smoothing each robot's own touch recovers about half of what is lost without one, and body maps gossiped between touching robots in a shared compass frame recover the rest (59% vs 41% vs 25% culminate; the map-vs-touch gap replicates on held-out seeds), while a lone robot still reaches the lamp better on every task tried so far."*

Lead with the oracle ladder and the two layers; the life cycle is the testbed. Pooled light is the second finding, defensible once the agreement-only control is committed. Say "touch-first, compass-referenced", never "from contact alone". M1–M3 and M6–M8 make a strong perspective; a full paper needs M4 and M5, and M5's outcome decides it.

### Note to the author

Your numbers are trustworthy: I regenerated everything from scratch and nothing changed. Your text is not yet: "Done" sits next to wording still in the abstract. Let a script check the response.

You have better news than you claimed: a slug that agrees on a random heading culminates 12%, and the map beats a smoothed touch-only arm by 18 points. Put both in.

Then fix the channels R2 found. Occlusion is what makes a lone robot's job hard, and that is where the task the collective must win lives.

### Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| P1 | Verified soundness | 6 | No code bug and every committed number recomputes, but the abstract carries a run-average airtime about 7× below slug phase, a tuning-seed headline (59% vs 51% held out), and four wordings RESPONSE says were removed. |
| P2 | Reproducibility and hand-off | 8 | Contract and determinism tests pass and a clean `record.mjs` + `plot.py` run regenerates generated/ and figures byte-identically; AGENTS.md is current except `:83` and the 11 B/s figure, and the snapshot has no git history to verify pre-registration timing. |

### Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | 6 | Every Advisor claim checked holds (unfixed wordings, 59 vs 51, F = 0.27, slug-phase airtime); no change. |
| A2 | Statistical and experimental rigor | 7 | 7 | Pre-registered paired held-out design confirmed; the consensus confound weakens less than claimed (agreement-only control 12.5%), offset by unreplicated `tab_mech` and the steepness verdict that should be "not shown". |
| R1 | Robustness to hostile probing | 5 | 5 | No occlusion, turning does not deafen, `pairerr` 0 by default, and the airtime understatement are all verified. |
| R2 | Novelty and positioning | 5 | 5 | Bjerknes still missing and no BEECLUST arm confirmed; the "generic smoothing" objection is partly refuted by the 18-point map advantage over `nomaplp`, but that arm is not in the paper. |
| C1 | Significance of the contribution | 6 | 6 | The Champion's two-layer probe reproduces exactly; the significance is real but uncommitted, and the lone robot wins both tasks. |
| C2 | Clarity and narrative | 6 | 6 | Structure unchanged (S4 not done) and stale sentences confirmed at `:69`, `:159` and `:29`. |
| B1 | Hardware realism of the model | 7 | 6 | Builder's "channels stayed honest" misses two verified shortcuts on B1's own anchors: lamp bearing through robot bodies (no occlusion) and turning in place at 60°/s registering about 0.01 r/s against the 0.3 deafness threshold (`:439`). |
| B2 | Path to a physical build | 5 | 5 | No bench data, no pairing protocol, v1 diagrams and the DESIGN.md "Fig. 4" mismatch all confirmed. |
| N1 | Mechanistic fidelity | 7 | 7 | Stalk share (7.0%, 9/38) and the `:79` fix confirmed; `:211` and `:201` overstatements remain, as the Naturalist says. |
| N2 | Biology used for function | 7 | 7 | Saturation confound confirmed (57.7% / 53.6% of the arena); pooled light survives my agreement-only control, so the tested-borrowing credit stands. |
| P1 | Verified soundness | 6 | 6 | See above. |
| P2 | Reproducibility and hand-off | 8 | 8 | See above. |
