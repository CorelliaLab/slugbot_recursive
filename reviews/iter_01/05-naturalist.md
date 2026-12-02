# The Naturalist — Review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Naturalist (cell and developmental biologist, *Dictyostelium*) · **Recommendation:** Major revision · **Confidence:** 4 / 5 (high on the organism; I checked the robotics only where it touches the biology)

## Summary
*Bare `:NNN` references are lines of `sims/v4-relay-cycle.html`; paper lines are given as `slugbot.tex:NNN`.*

The swarm feeds, starves, relays click pulses as an excitable medium, streams into mounds, migrates as a slug toward a lamp, culminates, and splits into a front "stalk" and dispersing "spores". The life cycle runs in the organism's order, and every decision goes through one brain function with a contract test. This iteration fixes most of the factual problems I raised last round. Spores now really do wait for food (`sims/v4-relay-cycle.html:211–212`). Table 3 (`slugbot.tex:189–212`) now says "no" for group-size regulation, "first, not fastest" for pacemakers, and has an honest "tip keeps signalling: no" row. The paper's account of its own biology is now one a biologist can mostly trust.

The weak point is still N2: the biology is mostly not tested for function. The relay ablation (and, indirectly, the listening pauses) are the only biological mechanisms with an outcome attached. None of the ablations I asked for were run (RESPONSE.md S3: "Not done: refractory = 0 and food-trigger ablations"). The feeding stage, germination and the stalk/spore split still appear in no reported number (`experiments/jobs.mjs:137` sets `food0: 0, regrow: 1e9`). So I ran the refractory ablation myself (below). It shows the refractory period does real work, which is good news for the authors and should be in the paper.

## Strengths
- **Food-gated germination is now real.** Dispersed robots set `m.dorm=true` (`:267`, `:273`), do not get hungry, and wake only when `obs.food.here` or a food scent is sensed (`:211–212`). That matches spores, which stay dormant until conditions (bacteria, from memory) favour germination. This answers last round's W2 in code. One side effect is attractive: with no food, the stalk now stays put indefinitely, which is closer to a dead stalk than the old 20 s timer was.
- **Honest table.** The corrected Table 3 rows, and the limitations paragraph (`slugbot.tex:365`) listing reversed slug shape, braking interior, silent tip and unregulated stalk ratio, are exactly what I asked for.
- **Direct culmination in the light is accidentally faithful.** The response notes that "a mound that forms inside the light culminates in the same step it turns slug" (RESPONSE.md, Tests). Real aggregates under overhead light and in dry, low-ammonia conditions can skip slug migration and culminate in place, while darkness and high humidity favour long slug migration (from memory). The paper should claim this as a feature rather than mention it as a test quirk.
- **Stop-and-go chemotaxis.** Robots move for 4 s after each pulse and then hold still until the next wave (`:239–245`). Aggregating amoebae also move in steps, with a burst of directed movement as each wave front passes and little net movement in between (from memory; Alcantara & Monk, 1970s). The robots stop for a different reason (their microphones are deaf while driving), and their duty cycle is high (4 of 6 s, against roughly a third of the period in the organism, from memory). But the pattern is right, and Table 7 shows it matters: deaf robots without pauses succeed in 1/20 and 8/20 runs, against 12/20 and 13/20 with pauses (`tab_robust.tex`).
- **The relay remains the best piece of borrowed biology.** It has a delay, a refractory period, entrainment by the first firer, and bearing taken only from the accepted pulse (`:223–232`). Without relay, success drops from 72% to 12% pooled (`tab_cycle.tex`).

## Weaknesses
1. **[major] Only the relay is ablated by the authors; the rest of the borrowed biology has no measured job (N2).** All outcome runs start starved (`jobs.mjs:137`), so the starvation trigger is never compared with any alternative, and feeding and germination never run. The stalk/spore split, stalk share and stalk lifetime appear in no results file. The limitations paragraph admits the feeding gap (`slugbot.tex:365`), but Table 3 still lists eleven "yes/partly" mechanisms of which one has a control. **My probe** (scratch copy, `/tmp/scratch1-naturalist/`; `jobs.v4cycle` with `over:{refr}`, same 10 seeds as `cycle_outcomes`, default condition) supplies one of the missing controls. I first reproduced N=35 seed 11 exactly (success, culminated 0.54). Then:

   | N | refractory | success /10 | culminated | paired Δ culminated | first slug (s) |
   | --- | --- | --- | --- | --- | --- |
   | 35 | 4 s (default, committed) | 9 | 0.64 | — | 89 |
   | 35 | 1 s | 6 | 0.59 | −4 pts (7/10 worse) | 98 |
   | 35 | 0 s | 5 | 0.44 | −20 pts (9/10 worse) | 224 |
   | 50 | 4 s (default, committed) | 8 | 0.60 | — | 84 |
   | 50 | 1 s | 7 | 0.53 | −7 pts (7/10 worse) | 86 |
   | 50 | 0 s | 2 | 0.35 | −25 pts (8/10 worse) | 194 |

   With no refractory period, aggregation takes over twice as long and the culminated share falls by 20 to 25 points. A caveat: `refr=0` still leaves a 0.3 s dead time while a relay is pending (`fireAt>=0`, `:223`), so this is "almost no refractory period". The paper says the refractory period is why pulses "travel outward as waves and cannot travel back" (`slugbot.tex:168`). This probe is the evidence for that sentence, and it belongs in Table 4/5.
2. **[major] Fates are assigned at the wrong time, so the stalk cannot do the job it has in the organism (N1).** The role is chosen only when a robot enters stage 4, after culmination, from its position on its own map (`:145–150`). In *Dictyostelium*, prestalk and prespore fates are set in the mound, prestalk cells sort to the tip, and the tip then organizes the slug. Here the "stalk" never leads, steers or signals. The realized stalk fraction is neither regulated nor reported. Table 3's "partly" rests on the 20% number alone. This is unchanged from last round and is not mentioned in RESPONSE.md.
3. **[major] There is still no Table 3 row on how the slug is coordinated.** Each robot steers on its own light reading and its own map COM (`:252–262`). In the real slug, the anterior tip steers and the rest follow, coordinated by cAMP waves from the tip. This is the paper's main contribution and also its largest departure from the organism, and it is still not in the table (my W7 last round). The "tip keeps signalling: no" row covers half of it.
4. **[minor] "Pacemakers arise; fastest wins → partly" is still generous.** All pacemakers fire with the same 6 s period (`:232`), so the faster centre can never win. In the organism, centres compete by frequency and the period shortens over aggregation (about 6 to 2 min, from memory). Population-level firing also turns on through a density-dependent transition (Gregor et al. 2010, already cited as `gregor2010onset`), not through a lone cell's timer. "No" would be accurate.
5. **[minor] Several slugs are not a failure in the organism.** A field of amoebae normally splits into many aggregation territories, each making its own fruiting body. The success criterion (≥50% of the swarm culminated and the first body at the lamp, `slugbot.tex:299`) penalizes a biologically normal outcome. At N = 80 the first culminating body is 14% of the swarm (`tab_cycle.tex`). Report the share of slugs (or of robots in slugs) that reach the light *per body* alongside the pooled criterion. Likewise, not every amoeba aggregates: a minority stay behind as non-aggregating "loners" (from memory, discussed as bet-hedging in the 2010s). A third of the robots is more than I would expect, but a non-zero remainder is not unbiological.
6. **[minor] Wording.** "Phototaxis away from food" (`slugbot.tex:206`) is still muddled: slugs move toward light, and leaving the feeding zone follows from that. The real cue is "migrate toward light and heat until conditions favour culmination". The hunger threshold (25 s) is only about 4 relay periods, while competence in the organism takes hours of starvation, many periods. That is fine for simulation time, but say so in the parameter appendix.
7. **[minor] Stalk robots revive.** In the organism, stalk cells vacuolate, build cellulose walls and die. Here they revive on food like spores (`:211–212`). This is fine for robots, which should not be thrown away, but name it in Table 3 ("stalk dies: no, revives on food").

## Requests for the next version
1. Add the refractory sweep (0, 1, 4 s) to `cycle_outcomes` as a paired arm, and cite it at `slugbot.tex:168` (W1).
2. Run one sweep with feeding switched on (`food0 > 0`) and a food-beacon or timer trigger in place of starvation, so starvation and germination appear in at least one number (W1).
3. Add Table 3 rows for slug coordination, frequency competition ("no") and stalk death ("no") (W3, W4, W7).
4. Report the realized stalk fraction per body, with its spread across seeds, and a per-body arrival metric (W2, W5).
5. If fates move into the mound, test whether front-sorted prestalk robots that keep clicking improve recruitment (Borrow #1).

## Questions for the authors
1. With `refr = 0`, do waves become disorganized (re-excitation, ringing) or do robots simply lose their bearing? A wave-count or bearing-error trace would show which mechanism fails.
2. How many robots end up as stalk at N = 50 and N = 80, and does any later behaviour use the stalk?
3. Among the robots that never join, how many last heard a pulse before the pacemaker turned slug, and how many never heard one (out of earshot)?

## What *Dictyostelium* actually does
| Real mechanism | What the work does | Accurate? | Missing |
| --- | --- | --- | --- |
| Starvation (hours) makes cells competent | Hunger threshold (25 s) → competent (`:216`) | Yes (time scale compressed) | Never tested; all runs start starved |
| Fed early cells return to growth | Food during stage 1 → feed (`:220`) | Yes | — |
| Collective firing switches on with density (Gregor 2010) | Any lone competent robot fires after 12–36 s | No | Density-gated firing (Borrow #2) |
| cAMP relay with delay and refractory period | 0.3 s delay, 4 s refractory | Yes | Refractory never ablated in repo (my probe: −20 to −25 pts) |
| Adaptation: ignore the back of the wave | Bearing only from the accepted pulse | Yes | — |
| Faster centres capture territory; period shortens | Fixed 6 s period, first wins | No (table: "partly") | Frequency competition |
| Stepwise movement with each wave | Move 4 s, then listen | Yes in pattern, different cause | — |
| Many territories, many fruiting bodies | Several slugs | Yes | A metric that treats it as normal |
| Fates set in mound; prestalk sorts to tip | Role chosen after culmination by map position | No | Early fate, sorting |
| Tip signals through mound and slug | Signalling stops at slug onset (`:144`) | No, named | — |
| Slug led by tip, coordinated by waves | Each robot steers on own light and map | No, not named | Table row |
| Slug narrow at tip; most cells crawl | Wide head; interior brakes | No, named | — |
| Phototaxis, thermotaxis; slug as a lens | Each robot reads lamp on its own | Partly | Body-level gradient sensing (Borrow #1) |
| Overhead light/drying → culminate, can skip migration | 20% of map lit → culminate; mound in light culminates at once | Yes | Claim it |
| Stalk ~20%, regulated; stalk cells die | Front 20% of own map; revive on food | Partly | Regulation, report the fraction |
| Spores germinate on food | Dormant until food sensed (`:211`) | Yes (fixed) | Never exercised in a run |

## Borrow these next
Ranked by how much I expect each to help the paper's own open problems (a task where the collective wins, recruitment, fragmentation).

1. **The slug as a body-level gradient sensor.** The slug does not phototax by each cell reading the lamp. From memory, the slug acts as a cylindrical lens that focuses light on its far side, and slugs follow thermal gradients far shallower than one cell could resolve. The robots already gossip an at-site flag (`:203`). Have them gossip their quantized intensity (8 levels, Table 1) instead, and let each robot fit a gradient across its own map. A 50-robot body spans about 15 r. A shallow or noisy gradient that one robot's 8-level sensor cannot resolve could then be climbed by the body but not by a lone robot. That is the "task where the collective wins" the paper says it lacks (`slugbot.tex:365`, open question 6), it uses the maps, and it is the organism's own trick. Test it as lamp gradient steepness vs. success, slug vs. single robot.
2. **Density-gated, frequency-competing centres.** Let a robot fire spontaneously only after it has heard or touched k other starving robots recently (Gregor's dynamic quorum, already cited). Let a pacemaker's period shorten as its own map grows. Small, isolated centres then stay silent, and the larger centre out-paces and absorbs its neighbours. Prediction: fewer, larger slugs at N = 80 (currently 3.9 slugs, first body 14%).
3. **Fates set in the mound, prestalk at the front, tip keeps clicking.** Choose roles at slug onset, biased by internal state (battery is the obvious analogue of the nutritional and cell-cycle bias on fate, from memory). Prestalk robots move to the front, keep clicking during migration so stragglers still hear the body, and stay as the stalk. My crude probe last round (old pacemaker keeps clicking wherever it is) did not help. The tip must be at the front for this to work.
4. **Ratio regulation by gossip.** If the prestalk share in a robot's map falls below 20%, the frontmost prespore robots convert, as each half of a cut slug restores its proportions.
5. **Interior crawling.** Braked robots push weakly toward the head, as cells throughout the slug contribute motive force (from memory).

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| N1 | Mechanistic fidelity | 7 | Order and triggers are right, germination is now food-gated and Table 3 is mostly honest; fate timing and slug coordination are still wrong, and one is unnamed. |
| N2 | Biology used for function | 5 | Only the relay (and the listening pauses) are tested; starvation, feeding, germination and the stalk appear in no number, and the refractory ablation exists only in my probe. |
