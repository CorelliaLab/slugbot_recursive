# The Champion — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Champion · **Recommendation:** Minor revision · **Confidence:** 4 / 5

## Summary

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

## Strengths

1. **The mechanism result is real, clean and transferable.** Table `tab_mech` (`paper/generated/tab_mech.tex`) does what I asked for last round. Three oracle arms each change one thing:
   - exact positions refreshed at map rate: 21/40;
   - exact positions of map members in contact only: 2/40, −27.5 points, McNemar 27:0;
   - the true touching component unioned over the last T seconds: 23/40, −5.8.

   I read the oracle code (`sims/v4-relay-cycle.html:420–423`). `posc` keeps the full map count `K` and only drops non-contact members from the COM, and `win` uses true positions of remembered members. So the contrast isolates COM *membership* from size and geometry. The resulting claim is: "what a reshaping body needs from a distributed estimator is membership hysteresis, not accuracy." That claim is new, falsifiable, and survived a control that could have sunk it. It applies to any gossip-based centroid or consensus estimator in a body whose contact graph is constantly rewiring.

2. **The authors ran the baseline that could embarrass them, and reported it in the abstract.** The `photo` arm beats own maps in all 40 pairs (+30.8, CI +25.8 to +35.7). The dim-lamp H2b fails as pre-registered (`experiments/PREREG_iter02.md:3,10`), including the disclosure of four single-seed probes run before the design was frozen. This is unusually good scientific conduct. It also turns the paper's open problem ("a task the collective must win") into a well-posed challenge for the field rather than a hidden weakness.

3. **Dim-lamp H2a is a genuine collective-sensing result.** The plane fit across the map raises culminated share from 25% to 52% (paired −26.3, CI −38.6 to −14.1; `tab_dim.tex`). The same maps that hold the body together let it read a gradient that gives no robot a bearing. This links the work to Berdahl et al. 2013 and Winfield and Nembrini 2012, and it is the result the collective-sensing literature will care about.

4. **The biology now bites.** A refractory period of 0 s costs 24.3 points (11/40), and the first slug forms at 180 s against about 90 s. The excitable-medium relay therefore does functional work rather than decoration.

5. **The hardware path is concrete.** Broadcast gossip at about 11 B/s per robot is equivalent within ±10 points at N = 50 (90% CI −9 to +1). "Robots must stop to hear" is quantified (`tab_robust`: no pauses drops N = 20 sharply). A builder knows what to measure first.

## Weaknesses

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

## Requests for the next version

1. Reframe the title and contributions around the mechanism (Fix 1 below).
2. Reorder the paper: contract → map → maps vs touch-only vs oracles → mechanism → dim lamp and baseline → scaling → hardware → life cycle and biology table. Reconcile or remove the "Runaway breakaways" lesson.
3. Add one paired-difference forest plot covering all arms against own maps, with Δ culminated share and 95% CI, pooled over N.
4. Report the dev-seed versus fresh-seed check. Either re-run `tab_mech`'s key oracles on fresh seeds, or soften open question 3.
5. Fix the Limitations feeding sentence and the "a second" wording.

## Questions for the authors

1. Were the default parameters (T = 4 s, refractory, settle time, thresholds) tuned while watching seeds 11–110? If so, say so, and treat seeds 121–220 as the held-out set.
2. How do you reconcile the "Runaway breakaways" lesson (drop departed robots from the COM) with `posc` collapsing? Is the difference that "departed" means gone for longer than T?
3. Does the dim-lamp plane fit still help under the broadcast radio budget? The light level travels in the entries, and that is the configuration a builder would run.
4. In `photo`, robots never enter the slug stage (maxSlugs ≈ 0). Is the culminated-share endpoint then measuring arrival at the lamp rather than anything the life cycle is for? If so, say so: it strengthens the case that a different task is needed.

## The case for acceptance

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

## Fixes that get this over the line

In priority order, smallest first:

1. **Retitle and re-lead (text only, highest leverage).** For example: "Contact-gossiped body maps give a deforming robot collective membership that outlasts contact". Make the first contribution bullet the oracle ladder (posc 2/40 → win 23/40 → own maps 29/40). Make the second bullet the dim-lamp collective sensing. Keep the lone-robot baseline as the third bullet, framed as the open challenge. The life cycle becomes the testbed, not the claim.
2. **Move Sec. 4 and the Lessons list to an appendix, and fix `slugbot.tex:159`** (text only). Either delete the "Runaway breakaways" bullet or add one sentence reconciling it: "robots gone longer than T" versus "briefly out of contact".
3. **One forest-plot figure of paired Δ for every arm** (re-plotting only). It replaces Fig. 6 in the main text, makes the 28:0 and 27:0 contrasts visible at a glance, and kills the per-N temptation.
4. **Re-run `default`, `oraclepos` and `oraclewin` on seeds 121–220 (about 120 runs, about 30 min on 4 cores).** If the roughly 5-point gap vanishes, as my 20-run probe hints (−1.6, CI −9.2 to +6.1), delete open question 3 and state that the defaults were chosen on seeds 11–110. That is a cheap win in credibility.
5. **Correct the two small inconsistencies** (feeding in Limitations, "a second" of memory) and drop "This is a perspective" from the abstract for the ANTS/DARS version.

A BEECLUST arm and a task the collective must win remain the natural next paper. This one does not need them if it claims the mechanism rather than the cycle.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| C1 | Significance of the contribution | 7 | The membership-hysteresis mechanism (posc 2/40 vs win 23/40) and contact-map collective sensing are citable and true; the title's life-cycle claim is weakened by a lone robot winning on both lamps. |
| C2 | Clarity and narrative | 6 | Prose is honest and readable, but the best result still comes after v1-era material, a Lessons bullet contradicts it, and no figure shows the mechanism or the paired effects. |
