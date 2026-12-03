# The Builder — Review of "Contact-built body maps carry a slime-mold life cycle in a simulated robot swarm" (perspective v3, iteration 02)

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about real-world readiness, not whether this passes academic review. I build small robots, firmware and cheap sensor boards. I checked what I could count or run, and I skipped math I couldn't follow. Title paraphrased from the abstract.*

## Summary

The robot is a 200 mm mecanum puck. It has a Velostat bumper ring read through a mux, an ESP32-S3, and an LED ring. The decentralized build adds a BNO085, two INMP441 mics, a piezo, four phototransistors and a floor sensor. The BOM comes to $121 (camera-assisted) or $164 (decentralized), and I re-added `hardware/bom.csv` and got $121.31 and $164.07. In simulation, the swarm runs a *Dictyostelium* cycle on maps that each robot builds from gossiped contact lists.

This round answered the two things I pushed hardest on last time:
- **A buildable radio mode now exists in the sim and runs the whole life cycle** (`bcast`, `sims/v4-relay-cycle.html:212`, `:436`).
- **Neighbour-motor deafness is modelled** (`deafnb`, `:390`).
- Compass-bias rows, short/noisy-lamp rows and 15% pairing-error rows were added at N = 50 with 20 seeds (Table 7, `paper/generated/tab_robust.tex`).
- DESIGN.md's self-contradictions are fixed, and it now states the floor area per N (`hardware/DESIGN.md`, "Floor area").

That's real progress, and the radio question is now basically settled in the project's favour.

Two things haven't moved:
- **Nothing has been built or measured, four iterations running.** `RESPONSE.md` S5: "Not done (no hardware)."
- **Each hardware stress is only ever tested alone.** I ran the stresses together, and the cycle loses about 20 points of culminated share. At N = 50 success falls from 13/20 to 2/20. The paper's "a few points at most" reading of each row doesn't survive the stresses compounding.

## Strengths

1. **The broadcast radio is a sane model of ESP-NOW.** It sends one frame per period holding only unsent entries, refreshes its own entry every T/2, and the frame is kept only by robots whose own contact list holds the sender (`:207`, `:212`, `:436`). The frame is sent only when the robot touches someone and has something new. That is close to how I would write the firmware. At 1 Hz / 8 s it runs the full cycle: 12/20 against 13/20 at N = 50, equivalent within ±10 points (Table 7). My combined runs measured 10–11.5 payload bytes/s per robot, matching `\bytesBcastFifty` = 11.
2. **Deafness from a touching neighbour's motors is now charged.** It costs 9/20 vs 12/20 at N = 20 and 10/20 vs 13/20 at N = 50, and the paper says "not shown harmless" (`slugbot.tex:372`). That's honest.
3. **Equivalence margins were set before the runs.** "Tolerated" now means a paired 90% CI inside ±10 points (`slugbot.tex:370`). That's the bar I'd want before telling a hardware team "don't worry about X".
4. **The design doc is coherent again.** The v3 header is in place, the "well within ESP-NOW" line is gone, and the airtime paragraph and the broadcast paragraph agree. The floor-area paragraph does the arithmetic I asked for (0.9 m² per robot, 18 m² for 20) and admits that the 9 m² camera arena holds about 10 robots.
5. **It reproduces.** My `default` runs at N = 20, seeds 11 and 22, match committed `cycle_robust.json` exactly (culminated 0.40 and 0.55, success false and true).
6. **It is candid about the business case.** The abstract says a lone robot heading for the lamp beats the collective on both lamps. An industry reader needs that sentence, and it's there.

## Weaknesses

1. **[major] Hardware stresses are tested one at a time, and they compound.** A real robot gets all of them at once. I ran one combined condition, `{bcast:1, mhz:1, ttl:8, deafnb:1, yb0:15, pairerr:5, lrange:30, ln:30}`: the buildable radio, neighbour deafness, the compass bias the paper calls tolerated, the pairing error the paper calls tolerated, and the short noisy lamp I asked about last round. I used the 20 committed seeds, paired against the committed defaults (scripts in `/tmp/scratch2-builder/`, `one.mjs`, `combo.jsonl`):

   | Condition | N = 20 success | Culminated | Δ paired (95% CI) | N = 50 success | Culminated | Δ paired |
   |---|---|---|---|---|---|---|
   | Default (committed) | 12/20 | 51% | — | 13/20 | 57% | — |
   | All stresses | 5/20 | 32% | −18.8 ± 15.3 | 2/20 | 37% | −20.0 ± 7.9 |
   | All except the lamp stress | 9/20 | 44% | −7.0 ± 9.8 | 6/20 | 45% | −12.3 ± 7.4 |

   Compare that with the outcome table (`tab_cycle.tex`). Touch-only steering with ideal channels culminates 34% at N = 20 and 20% at N = 50 (10 seeds, not paired with mine, and not itself stressed). So under realistic combined stress at N = 20, the map's advantage over touch alone is roughly gone. At N = 50 some of it survives. Under combined stress, Sec. 7.2's sentence "A buildable radio budget therefore costs a few points at most" (`slugbot.tex:374`) is true only of the radio alone. This needs a "realistic hardware" row in Table 7. I'd also run the own-map vs touch-only comparison again under it, because that comparison is the paper's main claim.
2. **[major] Zero bench data.** `skin`, `tnoise`, `tthr`, `brake`, `bnoise`, `hear` range, `deaf` threshold, pairing error and compass bias are all guesses. The paper says so (`slugbot.tex:402`). After four rounds this is the single biggest thing holding B2 down. The cheapest test settles the risk the paper ranks first: one robot, two INMP441s and a piezo, recording at 0.5, 1 and 1.5 m with zero, one or two running N20s touching. That's about $30 and an afternoon (DESIGN.md already describes it under "Hearing next to running motors"). The 30 mm/s deaf threshold and the 1.5 s listening window are the parameters the cycle is most sensitive to. With no pauses, success is 1/20 at N = 20 (Table 7). They need a measurement behind them.
3. **[major] Contact pairing is free, instant and unbudgeted.** The sim pairs at contact onset in zero time with no radio traffic (`:383–386`). I instrumented a default N = 20 run (seed 22, 300 s, `onsets.mjs`): **0.96 contact onsets per robot per second**. That is as many pairing events as the robot sends gossip frames at 1 Hz. Swarm-wide it's about 19 events/s at N = 20 and about 50/s at N = 50. A scheme that matches on onset timestamps alone will see several unrelated onsets inside any ±20 ms window, so it has to match on the compass bearing (opposite sectors) as well. None of this is in the design, and its traffic isn't in the 11 B/s figure. DESIGN.md still describes the radio scheme only as "I felt contact on sector k at time t". My question from last round is still open: how is a 60 s contact re-confirmed after a dropped frame?
4. **[major] The compass is the most fragile sensor, and it's modelled as the friendliest.** The sim gives each robot one fixed bias plus drift (`yb`, `:373`). Indoors, the magnetic field varies with position: rebar, steel table legs, cable trays. And on this robot the BNO085 sits about 6 cm above four N20s, which carry permanent magnets and magnetic-encoder discs, with current changing under PWM. That's from general practice; I didn't measure it. The robot holds a fixed yaw on that compass, so its touch sectors and every map bearing inherit the error as it moves around the room. `RESPONSE.md` S1 says the spatially correlated disturbance is "Not done". 30° static bias already costs 6–8 points (Table 7). A field map of the actual arena floor, taken with one BNO085 on a cart, would tell you whether this is fine or a showstopper.
5. **[minor] The airtime figure is payload only.** `m.bytes += 7+3*links` (`:212`) has no frame header or PHY preamble. Each ESP-NOW frame carries a few tens of bytes of 802.11 overhead plus a preamble (from memory), so on air the swarm uses several times the "5 kbit/s for 50 robots". At ≤ 1 frame/s per robot that's still only a few percent of one channel, so the conclusion holds. But a firmware engineer will budget frames per second, not bytes. State it that way.
6. **[minor] The diagrams are still from v1, with the wrong mux pins.** DESIGN.md says so itself (`:13`, Wiring caption), and paper Fig. 6 reuses them. This has been flagged for three rounds, and it takes about an hour of redrawing.
7. **[minor] Stale cross-references.** DESIGN.md says the pairing-error sweep is "Fig. 4 of the paper", but it's Fig. 3 in the compiled PDF. DESIGN.md's gossip paragraph counts "6 + 3 bytes per link", while broadcast counts 7 + 3 (`:212`).
8. **[minor] The paper still says "hardware-honest channels"** (`slugbot.tex:71`, `:100`), while Sec. 9 and the Table 7 caption say "hardware-motivated" and "best guesses … not measurements". Use the second phrase everywhere until something is measured.
9. **[minor] Assembly still won't scale.** Hand-wired protoboard, no carrier PCB (DESIGN.md "Wiring (no custom PCB)"). Fine for 3 robots, a soldering marathon for 20.

## Requests for the next version

1. A **"realistic hardware" row** in Table 7 combining broadcast 1 Hz / 8 s, `deafnb`, 15° compass bias, 5% pairing error and a short noisy lamp, at N = 20 and 50 with 20 seeds. Also run the touch-only arm under the same stresses, so the main comparison is shown under build conditions.
2. **One bench sheet with any real number.** The mic-next-to-motors test comes first. Then the Velostat force curve on one sector, and the braked-mecanum push test.
3. **A specified pairing protocol** (onset timestamp + compass bearing + sector), with its message cost added to the airtime figure. Simulate its failure modes: two onsets in the same window, and re-pairing after loss.
4. **A spatially varying compass field** in the sim, even a smooth random field of 10–20°, plus a field-survey bench task.
5. Redraw both hardware diagrams. Fix the Fig. 4 reference and "hardware-honest".

## Questions for the authors

1. Under combined stress at N = 20, does own-map steering still beat touch-only on paired seeds?
2. What exactly does a robot transmit at contact onset? How does the partner disambiguate when two contacts start within the same 20 ms?
3. Where on the robot does the BNO085 go relative to the N20 magnets, and has anyone looked at its heading error while the motors run?
4. Is 1.5 s of listening enough once room echo is included? The sim hears only the nearest click, with flat 10° bearing noise.

## Will it fly?

| Component | Verdict | Why |
|---|---|---|
| Chassis, N20s, mecanum, DRV8833 | Yes | 4.7× speed headroom. Robots drive about 35% of the time, with about 7.5 motor starts per minute (my instrumented run), which is easy on N20s. Mecanum rollers will wear on a sealed floor; budget spare wheels. Pushability is unmeasured. |
| Velostat ring | Probably | Baseline tracking plus hysteresis is the right plan. The microswitch fallback ($3.20) is in the BOM. |
| Power | Yes | A cycle culminates in about 2–3 min against a ~50–80 min pack estimate. Protection board required. One charger per 3–4 robots is correctly planned. |
| ESP-NOW broadcast | **Yes** (up from last round) | ≤ 1 frame/s per robot, so a few percent of airtime at N = 50. Equivalent to the default at N = 50 (Table 7). |
| Contact pairing | Risky | It costs nothing in the sim, but on the robot it's about 1 event/s per robot with no protocol (W3). Tolerance to errors is good (15% is equivalent at N = 50). |
| Mics + buzzer relay | Plausible, unmeasured | Stop-to-listen is modelled, and so is neighbour deafness. Everything depends on the 30 mm/s threshold. |
| BNO085 compass | **Doubtful indoors** | Motor magnets nearby and a spatially varying room field (W4), with no spatial model yet. |
| Phototransistor lamp | OK to about 3 m | At N = 50 the short noisy lamp costs 13 points, and it is the largest single piece of my combined loss. |
| Everything at once | **Not yet** | 2/20 successes at N = 50 under combined stress (W1). |
| Camera oracle | ≤ 10 robots | The 9 m² arena (DESIGN.md admits this). |
| Hand-wired boards | ≤ 5 robots | Needs a carrier PCB. |

**Bottom line.** A 3–10 robot camera-assisted demo of the touch rules (build steps 1–4) can be built today from this BOM, and I'd fund it. The decentralized cycle is buildable in parts. Each subsystem passes alone in sim, but together they lose most of the margin, and the two weakest links (pairing protocol and indoor compass) have no design yet.

## Where this could make money or make noise

1. **Museum or science-centre exhibit (best bet).** The robots starve, pulse orange, stream together, crawl to a light and burst into spores, a cycle of about 2–3 minutes. The exhibit could run under a camera oracle with a controlled lamp and no compass, so it would never need the fragile channels. Missing pieces: auto-docking chargers, kid-proof bumpers, a fixed-length "show mode", and r ≈ 50 mm robots so 20 fit on about 5 m².
2. **Swarm-robotics teaching kit.** The sandboxed `makeBrain()` plus a contract test is a great "write it in the browser, flash it to the robot" loop. Missing pieces: the C++ port with observation replay (AGENTS.md open question 8), a carrier PCB, and a $60–80 variant.
3. **Infrastructure-free cohesion for packed robots (long shot).** The mechanism result travels: remembered membership, not exact geometry, holds the body together (`oracleposc` 2/40 vs `oraclewin` 23/40). Warehouse tote-robots in a jam, or modular robots in rubble, are where line of sight and RF are poor. Missing piece: a task the collective wins, ideally pushing, which a lone robot physically can't do.

## Small additions with big payoff

1. **The combined-stress row** (W1). It's an afternoon of compute and the most important number for anyone deciding to build.
2. **A mic-next-to-motors recording** on the site. It's one plot, and it answers the paper's own first-ranked risk.
3. **A modulated IR beacon instead of the lamp** (38 kHz LEDs with TSOP-style receivers, from memory). It's robust to room light, the range becomes a spec, and it closes the lamp stress that dominates my combined loss.
4. **Drop the magnetometer for a shared optical heading reference** (for example, one IR beacon on the wall that each robot bearings off at boot and then holds with the gyro). The design doc already names this as the fallback. Make it the plan.
5. **A carrier PCB** for the DevKit, two DRV8833s, the mux, the expander and the buck.

*Commands run (about 6 min of compute):*
- Copied the repo to `/tmp/scratch2-builder/repo`.
- `node /tmp/scratch2-builder/one.mjs <N> <seed> combo|combo_nolamp` called `v4cycle` with `cond: 'default'` plus the overrides above. Seeds 11–220 step 11, N = 20 and 50, outputs in `combo.jsonl` and `nolamp.jsonl`. Deltas are paired against committed `cycle_robust.json` defaults, with a t-interval.
- Default reproductions: seeds 11 and 22 at N = 20.
- `onsets.mjs` counted contact onsets and drive time in one default N = 20 run.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 6 | Broadcast radio and neighbour deafness are now modelled well, but stresses are only tested singly (combined they cost about 20 points), pairing is free and instant, and the compass has no spatial error. |
| B2 | Path to a physical build | 5 | BOM and DESIGN.md are coherent and costed, but there is still zero bench data, no pairing protocol, v1 diagrams and no carrier PCB. |
