# Reviewer 2 — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** Reviewer 2 · **Recommendation:** Reject · **Confidence:** 4 / 5

## Summary

Simulated disk robots run a scripted life cycle: starve, relay clicks, stream into a mound, turn "slug", crawl to a lamp, culminate and disperse. Each robot builds a private map of its body from compass-tagged contact lists, which are gossiped only to touching robots. The headline result: life cycles succeed in 72% of 40 runs on these maps, 2% with touch-only steering, and 52% with an exact-position oracle. The paper also gives a message-rate law, f* ∝ h^0.54 T^−1.09.

The revision is substantive. Several shortcuts I raised last round are gone. But my probes show that the benchmark does not need the collective machinery it is meant to showcase. A robot that just drives at the lamp does better on the paper's main continuous endpoint. The headline also runs at a message rate the paper says the hardware cannot carry. At the rate it proposes for hardware, the cycle loses ground.

## Strengths

- The response is mostly honest. Paired McNemar tests and a threshold sweep replace the unpaired CIs. Degraded maps now visibly fail Table 2 (45% body share). The 0.25 Hz "faster slug" I reported last round is now in the paper as a warning.
- Channel fixes are real. Pairing errors persist and name robots within 6 r (`sims/v4-relay-cycle.html:373`). Messages follow the paired ID (l.412). The brain receives a frozen `BRAIN_P` with no N (l.348, l.406).
- Committed results reproduce: N = 50, seed 11, default gives culminated 0.48, success false, matching `cycle_outcomes.json` exactly.

## Weaknesses

1. **[critical] The task can be solved without the collective, and does better that way.** Every robot reads the goal bearing from its own light sensor (`observe()`, l.382). I added one flag to a scratch copy (`photo`): starving robots drive straight at the lamp and stop when packed, with the relay off. Everything downstream is unchanged. Over the same 10 seeds at N = 50, paired with the committed default:

   | Arm | Success | Culminated share | First culmination |
   | --- | --- | --- | --- |
   | Own maps (committed) | 8/10 | 60.4% | 143 s (median) |
   | Lone phototaxis, no relay | 7/10 | **87.2%** | **63 s** |

   The paired gain in culminated share is +26.8 points (95% CI ≈ +16 to +37). All three phototaxis "failures" culminated 80–90% of the swarm. They fail only the 5 r front test (fronts at 6.9, 8.2 and 10.1 r), and 8/10 pass at 7 r. The limitations admit a lone robot "gets there faster" (tex l.365) and that BEECLUST is unrun. My probe shows the problem is larger than speed. On the paper's own endpoint, the relay, mound, slug and migration make things worse than having no collective at all. Caveat: this arm still uses the map-based onset and culmination triggers.

2. **[critical] The maps are not "built only from contact".** Every edge bearing is θ_ij = ψ̂_i + k_ij·π/4, read from a global compass (tex Eq. 3; tex l.239: "a shared compass frame means only positions … need solving"). Earth's field is a global reference shared by every robot. It is what lets the maps compose without solving for orientation, which is the hard part of the cooperative-localization problem the paper cites. Compass degradation is tested only on a preformed slug (COM error 2.25 r at 5°/√s). The life-cycle robustness table (Table 7) has no compass condition. `hardware/DESIGN.md:148` itself warns that bias is "much more near motors and steel tables", and a robot in a 50-robot mound sits next to many motors.

3. **[major] The headline runs at a message rate that cannot be built, and the proposed budget was never tested.** The default is 5 Hz, or 11.1 kB/s per robot. Sec. 6.2 concedes this is "more than a low-cost radio … carries", and `DESIGN.md:150` agrees, while `DESIGN.md:152` still calls it "well within ESP-NOW's throughput". The hardware budget is ≈ 0.91 Hz, sent as broadcasts of changed entries. That budget never appears in a life cycle. I ran 1 Hz at N = 50 over 10 seeds, still with per-contact unicast, which is cheaper on loss than the proposed broadcast:
   - success was 5/10 against 8/10 (3–0 discordant);
   - culminated share fell 11.8 points (CI ≈ −23.5 to −0.1).

   The paper's 0.5 Hz arm gives 28%. The conclusion that the law "gives hardware a budget" is therefore untested where it matters. A broadcast design also turns "messages travel only to robots the sender is touching", the stated novelty delta (tex l.90), into a receiver-side filter on a shared radio medium.

4. **[major] The finite lamp range is a no-op at half the sizes.** The arena scales with N (`build()`, l.357), and the lamp sits 6 r from the right wall. By my computation, no point of the N = 20 arena is beyond 60 r: the farthest is 50.5 r. At N = 35, 9% of the arena is out of range; at N = 50, 25%. The committed data agree. At N = 20, "unlimited light range" and the default have **zero** discordant pairs over 20 seeds (Table 7: +0 ± 0). Interior robots in a packed mound also read the lamp, because occlusion is not modelled (RESPONSE S1 "not done"). The "at-site" flag (I ≥ 0.5 after 8-level rounding) fires exactly when d ≤ 5.32 r. It is a calibrated proximity sensor for the goal disc.

5. **[major] The oracle results do not support the interpretation drawn from them.**
   - `oraclepos` gives the *true current* positions of every ID in the robot's map (l.400). That includes the 8% spurious members, robots that have already left. Sec. 4.1 ("Runaway breakaways") says that counting departed robots drags the COM and triggers a cascade. That is a plausible reason this oracle does worse. It is my hypothesis and I did not test it. Either way, "geometry is not the bottleneck" does not follow.
   - The "membership with memory" story rests on the touching-component oracle. Its failure is plausibly a timer artefact. The give-up rule `(oracle ? oracle.n : m.en) <= 1 && act === 0 && lost > 3` (l.250) fires after 3 s out of contact with the oracle. With maps, stale entries keep `m.en > 1` for up to T = 4 s longer. Nobody tested a matched-timeout oracle.

6. **[major] The "touch only, no map" control is mislabelled and untuned.** It replaces only the steering COM (l.255). Slug onset (`m.en ≥ nmin`), the culmination trigger (`m.esh`), the give-up rule and the stalk/spore role (l.150) all still read the map. Table 5 and the README nonetheless say "no map". The control reuses Eq. 1 constants, which are defined in blob radii, with a "blob" of n+1 contacts. That is a strawman, not a competent map-free controller. Its one success (N = 35, seed 44) is a degenerate run that succeeds identically in **all five** arms. There, the first culminating body is 2 robots and no slug of ≥ 3 ever formed.

7. **[major] "Success" is mostly recruitment, and the "slug" is a minority.**
   - The `failNoArrOnlyOwn` macro is 0: arrival never fails on its own.
   - In own-map successes, the first culminating body is a median 26% of N, and as little as 3%. N = 50 runs average 2.6 slugs; N = 80 runs average 3.9.
   - From `migSpeed` and the times in the committed JSON, I estimate that 4 of 28 own-map successes involved under 6 r of travel.
   - `migSpeed` reaches 59× wheel speed (`\migOwn` = 3.04). That metric is broken; the paper does not use it, but `numbers.tex` still exports it.

8. **[major] The statistics are adequate for direction, not for the words used.**
   - "Tolerates 5% pairing error and 60% message loss" (abstract) is a failure to reject with 20 seeds and CIs of ±8–9 points, with no equivalence margin. At N = 20 with 5% pairing error, success drops from 12/20 to 9/20 (5–2 discordant).
   - The default success rate also moves with the seed set: 13/20 and 12/20 in Table 7, against 72% pooled in the headline.
   - The paper makes six comparisons against own maps and corrects for none of them.
   - The knees use 5 seeds and have no CIs (RESPONSE M4, "not done").

9. **[major] The scaling contribution is overstated.** Contribution 3 says "tested on held-out body shapes" (tex l.69). Sec. 6.3 admits the shapes relaxed to round, with h at 8.2–8.6 against 8.3, and that log N fits as well as log h (R² 1.00 both). So "√h in the body's hop diameter" (abstract) is not identified: h and N are confounded. Fig. 5's caption also concedes that completeness *rises* when the slug fragments at low rates. The knee metric can therefore be met by breakup, which is the same pathology as last round's speed metric.

10. **[major] The novelty rests on a combination of known parts, and the closest neighbours are still missing.**
    - Added: BEECLUST, pulse-coupled oscillators, cockroach aggregation and cooperative localization.
    - Still absent (from memory, unverified): emergent taxis of a connected swarm toward a beacon (Bjerknes, Winfield and Melhuish, ~2007; the alpha algorithm); coordinated phototaxis of physically connected swarm-bots (Baldassarre et al., ~2007); consensus-based distributed centroid estimation (Olfati-Saber and Murray, 2004; Aragüés et al., ~2012), which gives the COM with O(1) state instead of flooding O(N) link-state; hormone-inspired control in self-reconfigurable robots (Shen et al., ~2002).
    - *Dictyostelium*-inspired robotics is still uncited (RESPONSE M6, "not done").
    - The paper concedes "each ingredient has precedent" (tex l.90).

11. **[minor]**
    - Deafness keys on the robot's own commanded speed, and rotation adds only `0.01·|w|` (l.410). A robot spinning at 60°/s therefore "hears", and neighbours' motors never mask clicks. Only the nearest click is heard, with no masking or echo.
    - The appendix tail-lag figure, the hardware diagrams and the video are from v1/v2.
    - The slug is still the wrong shape, and interior robots brake.

## Requests for the next version

1. Make a BEECLUST or lone-phototaxis baseline the primary comparison. Define a task the collective must win, such as an occluded lamp, clutter or pushing (W1).
2. Run the headline life cycle at the proposed hardware budget: broadcasts of changed entries at about 1 Hz, with airtime and collisions modelled (W3).
3. Add life-cycle arms with compass bias of 15–30° and spatially correlated magnetic disturbance (W2).
4. Make the lamp range bind at every N, for example by fixing the arena-to-range ratio, and add occlusion (W4).
5. Add two oracle variants: current members only, and one with a matched give-up timeout (W5).
6. Build a genuinely map-free control that is tuned in its own right (W6).
7. Report equivalence tests with stated margins, use ≥ 30 seeds for robustness claims, and give bootstrap CIs on the knees (W8).

## Questions for the authors

1. If lone phototaxis culminates 87% of the swarm in 63 s, what does the slug add on this benchmark?
2. Why does the abstract say "built only from contact" when every map bearing comes from a global compass?
3. Why is the headline run at 5 Hz if Sec. 6.2 says no low-cost radio carries it?
4. Does `oraclepos` count robots that have already left the body? What does it give if restricted to current members?
5. How do you reconcile `DESIGN.md:150` with `DESIGN.md:152`?

## Why this should not be accepted

1. **The benchmark does not need the mechanism (W1).** A non-collective phototaxis patch beats own maps by about 27 points of culminated share and culminates more than twice as fast.
2. **The central claim, "maps built only from contact", is false as stated (W2).** The maps depend on a global compass frame that the life cycle never stresses.
3. **The results hold only at an unbuildable message rate (W3).** At about 1 Hz, success falls from 8/10 to 5/10.
4. **The hardware-honest channels are partly cosmetic (W4).** The lamp range changes nothing at N = 20, and occlusion is absent.
5. **The mechanistic story is unsupported (W5, W6).** The oracle and touch-only arms are confounded, so "membership with memory" is an interpretation, not a finding.
6. **The novelty is a combination of known parts, and its nearest neighbours are uncited (W10).** The scaling law cannot separate h from N (W9).

## What it would take to change my mind

- On a task where lone phototaxis or BEECLUST fails, own maps clearly beat that baseline.
- The headline survives about 1 Hz broadcast gossip with airtime modelled, and compass bias of ≥ 15°.
- Oracle and no-map controls change one variable each. With those controls, the "membership with memory" mechanism still stands.
- The related-work section names emergent taxis, swarm-bot phototaxis and consensus centroid estimation, and the stated delta survives them.

*Probes:* I ran these on a scratch copy at `/tmp/scratch1-reviewer2/repo`. I added a `photo` flag in stage 1 of `makeBrain()`: drive along `m.light`, and stop when touching with gap < 3. Conditions were `photo: {photo:1, relay:0}` and `hz1: {mhz:1}`, run as `v4cycle` with N = 50 and seeds 11–110. Rows are in `/tmp/scratch1-reviewer2/probe_rows.jsonl`. Pairing, arena geometry and discordance analysis were Python on the committed JSON. I did not run `test_contract.mjs` this round.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| R1 | Robustness to hostile probing | 4 | Lone phototaxis beats own maps on culminated share; headline needs a 5 Hz rate the paper calls unbuildable (1 Hz: 8/10 → 5/10); global compass and every-robot lamp bearing unstressed. |
| R2 | Novelty and positioning | 5 | Key neighbours added, but delta is "the combination"; emergent taxis, swarm-bot phototaxis, consensus centroid estimation and Dictyostelium-inspired robotics still missing. |
