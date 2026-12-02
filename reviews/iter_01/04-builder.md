# The Builder — Review of "Contact-built body maps carry a slime-mold life cycle in a simulated robot swarm" (perspective v3, iteration 01)

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about readiness for the real world, not whether the paper would pass academic review. I build small robots, firmware and cheap sensor boards. I skipped the math I couldn't follow and checked what I could run or count. Title paraphrased from the abstract; I judged content only.*

## Summary

Wheeled mecanum robots, about 200 mm across, with a Velostat bumper ring, an ESP32-S3, two microphones, a compass and four light sensors. They run a *Dictyostelium*-style life cycle: they starve, relay clicks, stream into a mound, build body maps from contact lists, crawl to a lamp as a slug, then form a stalk and spores. BOM: $121 for the camera-assisted build, $164 decentralized (`hardware/bom.csv`, unchanged since v2).

Last round I said three simulated channels were easier than the hardware would be: hearing while driving, radio airtime and light. This round fixes the worst of them properly. Microphones go deaf above 30 mm/s, and the brain stops to listen (`sims/v4-relay-cycle.html:378`, brain lines 236–243). The headline cycle runs with that model (paper Sec. 7.1, Table 7). Last time a deaf robot that never paused killed the cycle. Now robots pause to listen, and the cycle survives with a cost: 12–13/20 successes against 17/20 with ideal hearing. That's the fix I asked for, and the paper reports the cost honestly. Pairing error is now persistent per contact, names a nearby robot, and is tested in the life cycle. Robots boot with a compass bias. The lamp has a range limit. I re-ran four more hardware stresses at N = 20 (below), and the cycle tolerated each one.

What hasn't moved: **nothing has been built or bench-tested, in three iterations.** The radio is still simulated as an unlimited unicast link with i.i.d. loss, at a default rate the authors' own arithmetic says the radio can't carry. The design doc has gone stale against the paper in places. The model is now close to honest, but the build path is still all on paper.

## Strengths

1. **Stop-to-listen is in, and it's the default.** `deaf: 0.3` r/s, `wmove: 2`, `wlisten: 1.5` (`v4-relay-cycle.html:289`). Robots move for 4 s after a pulse, then hold still (`:236–243`). Table 7 reports all three hearing variants on paired seeds: hearing while driving 17/17, deaf with pauses 12/13, deaf with no pauses 1/8 (`tab_robust.tex`). The paper's conclusion calls hearing on the move the assumption the cycle leans on most. That is the sentence I'd want a hardware team to read first.
2. **Pairing error is modelled the way it would actually fail.** The wrong ID is drawn from robots within 6 r and persists for the whole contact, and messages follow the wrong ID (`:371–375`). With 1–5% error, the culminated share stays within its paired CI at both sizes (Table 7).
3. **Compass bias exists, and DESIGN.md now has a calibration bench task.** It gives a 10° pass/fail line and a fallback, aligning robots at boot against a light or a wall (`DESIGN.md:148`). That's a proper spec.
4. **The airtime problem is admitted with numbers.** DESIGN.md:150 and paper Sec. 6.1 ("Cost") both say 50 robots at 5 Hz put several Mbit/s on one channel. Both propose a budget a radio can carry: broadcast changed entries at 1–2 Hz.
5. **Reproducible.** My reference runs match committed `cycle_outcomes.json` exactly at N = 20 (6/10, culminated share 0.555). Run times fit the battery: the median time to culmination is 126–132 s with listening pauses (`cycle_robust.json`, my computation), against an estimated 50–80 min per pack (`DESIGN.md:71`).
6. **Limitations are honest.** Sec. 9 says the feeding stage is in no reported number, nothing has been measured, and a lone robot reaches the lamp faster than the slug. That last admission matters a lot to an industry reader.

## Weaknesses

1. **[major] Zero bench data, three iterations running.** `skin`, `tnoise`, `tthr` and `brake` are still guesses (`DESIGN.md:185`, paper open question 2). `brake: 0.25` (`v4-relay-cycle.html:290`) sets how much a braked mecanum robot gives way when pushed (`:418–419`), and slug motion depends on it. It's still unmeasured. So are Velostat drift over 1,000 bumps, and click detection range and bearing error with motors on or off. Hearing, the risk the paper now ranks first, comes down to one microphone test that costs about $30 and an afternoon. Build plan step 1 (`DESIGN.md:185`) hasn't changed since v2.
2. **[major] The radio channel in the sim isn't the radio that will be built.** Each message still goes to each sensed contact with independent 10% loss (`:412`), and bytes are counted per contact (`:206`). The default is still 5 Hz (RESPONSE S4: "to keep results comparable"). The paper's own Cost paragraph says a cheap radio can't carry that. So every headline number runs at a comms load the authors agree is unbuildable, and the "buildable budget" (broadcast, changed entries only, 1–2 Hz, 8 s lifetime) has never been simulated in the life cycle. I ran the closest thing the sim allows, `mhz: 1, ttl: 8`, still unicast. At N = 20 on the 10 committed seeds the cycle held up: 5/10 against 6/10, a paired culminated-share change of −3.0 ± 17.8 points. That's good news the authors don't have in the paper. It still isn't broadcast-with-collisions, and N = 50 is untested (I ran out of compute budget). A simple broadcast model would settle it: one frame per robot per period, heard by all contacts, with loss rising with the number of senders in range.
3. **[major] DESIGN.md contradicts itself and the paper.** Line 150 says 50 robots at 5 Hz exceed ESP-NOW's capacity. Line 152 still says the same traffic "is well within ESP-NOW's throughput". Line 169 says "the knee follows the hop-count law of Sec. 6.3", but the paper now says the linear law fails and the knee goes roughly as √h (Sec. 6.4). The header still reads "system design (v2)" (`:1`). Both diagrams are still v1 with the wrong mux pins (`:13`, `:94`), and the paper's Fig. 7 uses them. For a builder, the design doc *is* the deliverable, and right now it disagrees with itself.
4. **[major] Hearing is modelled for the robot's own motors only.** The deaf rule looks at `u.v`, the robot's own speed (`:378`). The paper asks the right bench question: "can a robot detect a click while stopped next to running neighbors?" (Sec. 8). But the sim never charges for neighbours' motors, which are a few centimetres away through a shared foam bumper. Pauses aren't synchronized, so during streaming some neighbours are always driving. Position-hold under shoving (`DESIGN.md:94`) also means a "stopped" robot's motors may be running. Add a deafness term for "any touching neighbour driving faster than 0.3 r/s" and report it in Table 7. Two smaller gaps: the sim still reports only the nearest click, and bearing noise is a constant 10° off-axis (`:379`).
5. **[major] The floor area per N is still not stated (S6, not done).** `build()` uses 90 r² per robot (`:353`). That's 18 m² for 20 robots (about 5.4 × 3.4 m) and 45 m² for 50. The camera arena in DESIGN.md:55 is 3.8 × 2.4 m, which holds about 10 robots at sim density. The build plan wants 10–20 robots for the first slug (`:190`). Either the first demo packs robots more densely than anything simulated, or the camera and room in the doc are wrong. Table 7 also shows the arena interacting with sensor range: at N = 50, an unlimited lamp range takes success from 13 to 18 of 20, because a 6 m lamp can't be seen from parts of the 8.5 m arena.
6. **[minor] The light model is better but still generous.** The range is 60 r (6 m), but bearing noise is a flat 10° anywhere inside it, with no occlusion by neighbours (`:382`). Four phototransistors 100 mm off the floor, in a room with ceiling lights, won't read 10° at 5 m. Credit where due: I cut the range to 30 r and raised the noise to 30° at N = 20, and the cycle still got 6/10 (paired Δ −7.5 ± 20.2 points; not exactly seed-paired, because the change shifts the RNG stream). Light may not be the risk at N = 20. At N = 50 it plausibly is, per Table 7.
7. **[minor] Contact pairing still has no mechanism.** The sim pairs instantly at contact onset at no cost. DESIGN.md:158 still says only "I felt contact on sector k at time t". My question from last round, how a contact that has persisted for 60 s gets re-confirmed, is unanswered. The good news is the tolerance: at 15% error (my run, N = 20) the cycle got 5/10, paired Δ −9.0 ± 14.5 points. So a crude onset-matching scheme might be enough. That's worth saying in the paper, because it lowers the bar for the radio design.
8. **[minor] Assembly still doesn't scale.** It's hand-wired protoboards with no custom PCB (`DESIGN.md:90`). That's fine for 3 robots and painful for 20.
9. **[minor] README:20 calls the channels "hardware-honest."** "Hardware-motivated" is the truthful word until anything is measured. The paper itself says "best guesses … not measurements" (Sec. 9).

## Requests for the next version

1. One bench sheet with any real number: a Velostat force-vs-ADC curve for one sector, a braked-mecanum push test, and click detection with the robot's own motors running, and also with neighbours running. All three come from one robot plus one motor rig.
2. Simulate the buildable radio: broadcast once per period, changed entries only, at 1–2 Hz. Either make it the default, or add it as a Table 7 row at N = 20 and 50.
3. Add a row for neighbour-motor deafness, plus rows for the stresses I ran (compass 15°, pairing 15%, light 30 r / 30°), at N = 50 with 20 seeds.
4. State the floor area per N in metres, and either fix the camera arena or test a denser start.
5. Bring DESIGN.md up to date: lines 1, 13, 94, 152, 169, and redraw both diagrams.

## Questions for the authors

1. How will a persistent contact be re-paired after a dropped radio frame or a brief gap?
2. At N = 50, does the cycle survive the 1 Hz / 8 s broadcast budget?
3. How loud is an INMP441 pair next to two running N20 neighbours, through foam? Is 1.5 s enough time to listen?
4. What room will hold 20 robots at 18 m², and which camera covers it at about 2 mm/px?

## Will it fly?

| Component | Verdict | Why |
| --- | --- | --- |
| Chassis, N20s, mecanum, DRV8833 | Yes | 4.7× speed headroom (`DESIGN.md:17`). Pushability and roller wear are unmeasured; budget spare wheels. |
| Velostat ring | Probably | The baseline-tracking plan is right, and the microswitch fallback is in the BOM. Start with the switches if calibration stalls. |
| Power and battery | Yes | Protection is required (`:75`). A cycle takes about 2–3 min against roughly 50 min of battery. |
| ESP32-S3 + ESP-NOW | Yes at 1–2 Hz broadcast; no at the sim's 5 Hz unicast | The budget is in the doc, but not in the sim (W2). |
| Contact pairing | Risky but forgiving | No mechanism yet, but the cycle tolerates 5% (Table 7) and plausibly 15% (my run). |
| Mics + buzzer relay | Plausible with stop-to-listen | Now modelled for the robot's own motors. Neighbours' noise is the open question (W4). |
| BNO085 compass | Plausible | 15° static bias tolerated in my N = 20 run. Calibration task is in the doc. |
| Phototransistor lamp | OK at 3 m, doubtful at 6 m | Tolerant at N = 20 (my run). The range limit bites at N = 50 (Table 7). |
| Camera oracle | ≤ 10 robots | Arena size (W5). |
| Hand-wired protoboards | ≤ 5 robots | Needs a carrier PCB. |

**Bottom line.** A 3–10 robot camera-assisted demo of the touch rules (build steps 1–4) is buildable today from this BOM. The decentralized cycle is now *plausible*: the sim tolerates every single hardware stress I or the authors tried at N = 20. But "plausible" rests on zero measurements, and on a radio and a hearing model that are each one step easier than the real thing.

## Where this could make money or make noise

1. **Museum or outreach table (best near-term bet).** Fifteen to twenty robots that starve, pulse orange, stream, crawl to a light and burst into "spores" make a great 3-minute show, and a cycle really does take about 2–3 min. It needs smaller robots (r ≈ 50 mm, so 20 fit on about 5 m²), auto-docking for charging, and kid-proof bumpers. Small additions: an "attract mode" and a fixed-length show cycle.
2. **Swarm-robotics teaching kit.** A sandboxed `makeBrain()` plus a contract test, with a C++ port that replays recorded observations, is a nice "write it in the browser, flash it to the robot" loop. It needs a carrier PCB, a $60–80 variant (cheaper IMU, differential drive if the rules allow), and the replay test actually shipped (still open question 7).
3. **Infrastructure-free cohesion for packed robots (long shot).** The real finding is that membership with memory, not geometry, holds a body together. That could matter for robots in places where vision and RF are poor. Nothing here shows a task yet; the paper says so. A collective push through clutter is what would get industry to call.

## Small additions with big payoff

1. **A one-sector bench video** (force curve plus a push test) on the site. It's the most convincing single thing for a hardware audience.
2. **A broadcast radio mode in the sim** (W2): about 20 lines in `step()`, and it closes the biggest remaining sim-vs-hardware gap.
3. **A modulated IR beacon instead of the lamp.** A 38 kHz LED array plus TSOP-style receivers is robust to ambient light for a few dollars (common practice, from memory), and it lets the lamp range become a spec rather than a guess.
4. **A carrier PCB** with sockets for the DevKit, two DRV8833s, the mux, the expander and the buck. That turns 20 robots from a soldering marathon into an afternoon of assembly.
5. **Put my four stress rows into Table 7.** They are good news for the build, and they are cheap to run.

*Commands run:* copied the repo to `/tmp/scratch1-builder/repo`; `/tmp/scratch1-builder/sweep.mjs` ran `v4cycle` at N = 20 on seeds 11–110 with overrides `{mhz:1,ttl:8}`, `{lrange:30,ln:30}`, `{yb0:15}` and `{pairerr:15}` (results in `/tmp/scratch1-builder/out_20.json`). Success: ref 6/10, radio 5/10, light 6/10, compass 7/10, pairing 5/10. N = 50 was not run.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 6 | Deaf-while-driving, lamp range, persistent nearby pairing errors and compass bias are now modelled and stress-tested, but the radio is still per-contact unicast at an unbuildable 5 Hz default, and hearing ignores neighbours' motors. |
| B2 | Path to a physical build | 5 | Credible BOM, pin plan and power budget, but zero bench data after three iterations, a design doc that contradicts itself and the paper, v1 diagrams, no floor-area plan and no PCB. |
