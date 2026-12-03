# The Naturalist — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Major revision · **Confidence:** 4 / 5 (high on the organism; I checked the robotics only where it touches the biology)

## Summary
*Bare `:NNN` references are lines of `sims/v4-relay-cycle.html`; paper lines are given as `slugbot.tex:NNN`.*

The swarm feeds, starves, relays click pulses as an excitable medium, streams into mounds, migrates as one or more slugs toward a lamp, culminates, and splits into a front "stalk" and dispersing "spores". This round the authors did what I asked for most: they committed the refractory ablation (`tab_mech`: refractory 0 s costs −24.3 points, CI −31.9 to −16.8, 20:2 discordant pairs; the first slug forms at about 180 s instead of 90 s). They added a food-on arm, the Table 3 rows I requested (fastest pacemaker, tip leads, fates in the mound, stalk death), and, most pleasing to me, they built my Borrow #1: a dim lamp with no bearing, where each slug robot fits a plane to the light levels gossiped across its map. The fit is functional (52% vs 25% culminated, paired −26.3, CI −38.6 to −14.1). The honest result that a lone run-and-tumble robot still does better (81%) is reported in the abstract. As biology-for-function this is now a real paper.

What still falls short: the "stalk" share in Table 3 and Sec. 5 is a parameter, not what happens. My probe finds that about 8% of dispersing robots become stalk, and 5 of 13 runs make no stalk at all. The food arm barely exercises feeding. One limitations sentence now contradicts the new results. And a few biological characterizations are still loose.

## Strengths
- **The refractory period now has a measured job.** It is in `tab_mech`, it was pre-registered (`PREREG_iter02.md:13`), and the paper cites it where it claims waves "cannot travel back" (`slugbot.tex:171`). The committed −24.3 points agree with my probe last round (−20 to −25). This is the most organism-faithful control in the paper: in *Dictyostelium*, the refractory period is what makes cAMP waves propagate outward rather than reverberate (Tomchik and Devreotes, cited).
- **Collective gradient sensing was tried, and tried fairly.** The plane fit (`:166–170`) uses only gossiped light levels at map positions, the offsets drift like real uncalibrated photodiodes, the predictions were registered first, and the failed one (H2b) is reported as failed. The ablation "same maps, no fit" is the right single-variable control. A biologist reading `tab_dim` learns something true: pooling readings across a body helps that body, but the benefit can be smaller than the cost of forming the body.
- **Table 3 is now an honest ledger.** Ten of sixteen rows say "no" or "partly" for v3 (`slugbot.tex:200–215`), including the two I pressed hardest on: "Tip leads and steers the slug → every robot steers on its own map; no robot leads" and "Fates set in the mound → no". It is rare to see an inspired-by paper list its own departures this plainly.
- **Stop-and-listen is still the nicest accidental fidelity.** Hearing while driving would add 12–18 points; removing the listening pauses costs 11–30 (`tab_robust`). Aggregating amoebae also move in steps, a burst of directed motion with each passing wave and little in between (from memory, the classic time-lapse work of the 1970s). The robots arrived at this for a hardware reason, and it works.
- **Several slugs are now described as normal** ("The swarm does not move as one body", `slugbot.tex:311`), which matches a real field of amoebae splitting into many aggregation territories.

## Weaknesses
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

## Requests for the next version
1. Report the realized stalk share per body (mean, spread, share of runs with zero) from `cycle_outcomes`, and fix the text and Table 3 row to match. Better still, gossip role counts and regulate (Borrow #3).
2. Fix `slugbot.tex:402` and reword `:79`, `:211` and the hunger-threshold row (W3–W5).
3. Make the food arm a real feeding test: enough food that most robots eat for several hunger thresholds, patches that run out at different times, and a report of where and when the first pacemaker appears relative to the last food.
4. Run the dim lamp along a gradient-steepness axis (levels per 10 r), slug vs lone robot, so the crossover, if there is one, is located rather than guessed.

## Questions for the authors
1. Can you confirm the realized stalk fraction from your own seeds, and is my head-direction explanation right?
2. In the refractory-0 runs, do waves reverberate (robots re-fire on the back of their neighbours' pulses), or do robots mainly lose their bearing? A pulse-count trace per robot would tell.
3. Of the roughly one third of robots that never join, how many never heard a pulse at all?

## What *Dictyostelium* actually does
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

## Borrow these next
Ranked by how much each could help the paper's main open problem: a task the collective must win.

1. **Reach the regime where the slug really out-senses a cell.** Slugs follow temperature gradients far shallower than a single cell should resolve; the figure usually quoted is a few hundredths of a degree per centimetre (from memory, the thermotaxis work of the 1970s–80s). The body's edge is a long *spatial* baseline, and the slug moves too slowly for individual cells to compare over time. The robotic translation: make temporal comparison expensive for a lone robot rather than merely noisy. Use a gradient of well under one level per slug diameter. Give each robot a sensor offset that drifts on the robot's own travel time scale (`ltau` ≈ the time to cross a level), and add dither so the body's many quantized readings average below one level. Sweep steepness, as in Request 4.
2. **The slug as a lens: steer by differential thrust, not by fitting.** A real slug needs no compass bearing to the light. Its translucent body focuses light onto the far side, the cells there are stimulated more, and the slug turns toward the light (from memory, the Francis/Poff lens experiments). The robot analogue is a body-scale Braitenberg vehicle. Each edge robot scales its crawl speed by its own *local* light level, inverted so that the dimmer flank pushes harder and the body yaws toward the bright side. No plane fit, no map geometry, and only intensity is gossiped. It is cheap to add as an arm next to `dim`, and it tests whether the body can *be* the sensor rather than *compute* the sensor.
3. **Prestalk at the front, chosen early and regulated by gossip.** Assign roles at slug onset, not culmination. Gossip each robot's role in its entry, so a robot can see the prestalk share in its map. Convert frontmost prespore robots when that share is below 20%, and the rearmost prestalk when above, as cut slugs restore proportions (from memory). Then let prestalk robots keep clicking during migration. That fixes W1, and it gives the stalk a job: recruiting the third of the swarm that never joins.
4. **A quorum before anyone may become a pacemaker.** Starving amoebae secrete a density factor and only signal once enough neighbours are present (conditioned-medium factor; Gregor's dynamic quorum is already cited). Let a robot fire spontaneously only after it has heard or touched *k* distinct starving robots within a window. Prediction: fewer isolated centres, fewer and larger slugs at N = 80 (currently 3.9 slugs, first body 14%).
5. **Lift the spores: a goal one robot cannot reach.** The organism's own reason for being collective is the fruiting body: cells that die so that spores sit high enough to be carried away. The literal analogue is a site that "counts" only while *k* robots hold it at once, or a payload that needs several robots to push. Such a site is a fairer benchmark for a slug than a lamp every robot can see. It is the honest version of open question 6.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Stages run in the organism's order and Table 3 names nearly every departure, but the stated 20% stalk share is really about 8% (zero in 5/13 probe runs) and line 79 credits the organism with first-pacemaker-wins. |
| N2 | Biology used for function | 6 | The relay, refractory period, stop-to-listen and body-level gradient fit now each have paired controls, but the food arm barely feeds, the stalk/spore split drives no endpoint, and the borrowed collective strategy still loses to a lone robot. |
