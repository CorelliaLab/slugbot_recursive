# The Naturalist — Review of "Slugbot: Body Maps Gossiped Along Contacts Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Minor revision · **Confidence:** 4 / 5 (high on the organism; I checked the robotics only where it touches the biology)

## Summary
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

## Strengths
- **The pooled-gradient result now stands, and it is the right analogue.** A migrating slug compares light *spatially, across its body*. It does not compare over time, cell by cell (the lens effect; from memory, Francis and Poff). The plane fit across the map is therefore closer to how the real slug senses light than the `dimind` control is, and the paper now shows that the spatial version wins inside the body (`tab_dim`, `slugbot.tex:359`). I asked for this test last round. It was pre-registered (`PREREG_iter03.md`, "Dim lamp") and it held.
- **The refractory period still has a measured job.** It costs −24.3 points without it, and slug onset is delayed from 90 s to 180 s (`tab_mech`). This is the organism's own reason for outward-only waves (Tomchik and Devreotes, cited).
- **Table 3 remains an honest ledger, now with a measured number in it.** Ten rows say "no" or "partly". The stalk row now gives the realized 7%, not the parameter. "Fastest pacemaker wins → no" now agrees with the related-work text (`:79`, `:203`).
- **The limitations now state the biological departures in the authors' own words** (`slugbot.tex:452`): the slug is the wrong way round, interior robots brake, signalling stops at slug onset, and the stalk ratio is not regulated. The feeding limitation was fixed rather than deleted ("the two feeding rows … are the only ones that include feeding").
- **Stop-and-listen is still an accidental fidelity, and a good one.** Aggregating amoebae also move in pulses, one burst of directed movement per passing wave (from memory, the time-lapse work of the 1970s). The paper says so modestly (`slugbot.tex:162`).

## Weaknesses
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

## Requests for the next version
1. Remove the saturation from the double-gradient arm, or relabel it, and rerun the three `hi` arms (W1). Add one arm with `ltau` matched to the crossing time at each gain.
2. Report, from the existing `feed` runs, where the first pacemaker sits relative to the remaining food, the share of robots that ate, and the share of fed robots that end up in a slug (W2).
3. Fix Table 3 row `:211`, add the time-compression note to `:501`, and change `:201` to "partly" (W4–W5).
4. Fix `:52` and `:69` (W6), and add one sentence saying that the stalk and spores are not yet measured against any endpoint (W3).

## Questions for the authors
1. With the plateau removed, does the double-gradient lead still shrink? If it does, your mound-settling explanation becomes worth testing. If it does not, the steepness verdict becomes monotone, as pre-registered.
2. In `feed`, do robots that ate late ever catch the first aggregation, or do they form a second, later wave of mounds? The organism does both, depending on distance.
3. Last round's Q2 is unanswered: at refractory 0 s, do waves reverberate, or do robots lose their bearing? A per-robot pulse count would tell.

## What *Dictyostelium* actually does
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

## Borrow these next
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

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Stages and triggers come in the organism's order, and departures are named, including a realized stalk share. Fates are set late, the tip neither signals nor leads, pacemakers do not compete by frequency, and a few table rows still overstate the match. |
| N2 | Biology used for function | 7 | The refractory period, the relay and spatially pooled light sensing are each tested against controls that could have failed, and they help. The steepness axis is confounded by saturation, and the stalk, spores and feeding still change no measured endpoint. |
