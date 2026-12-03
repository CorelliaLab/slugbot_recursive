# 4 · The Builder — Review of "Body Maps Gossiped Along Contacts" (slugbot perspective v3, iteration 03)

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about whether this can be built and work in a real room, not whether it passes academic review. I build small robots, firmware and cheap sensor boards. I checked what I could count or run and skipped the math I couldn't follow. Scratch files are in `/tmp/scratch3-builder/`.*

## Summary

The robot is unchanged from last round: a 200 mm mecanum puck with four N20s, a Velostat bumper ring read through a mux, an ESP32-S3 and an LED ring. The decentralized build adds a BNO085, two INMP441 mics, a piezo, four phototransistors and a floor sensor, for $121 (camera-assisted) or $164 (decentralized) (`hardware/bom.csv`). In simulation the swarm runs a *Dictyostelium* life cycle, steering on maps that each robot builds from contact lists gossiped between touching robots.

This round did the one big thing I asked for. My "all hardware stresses at once" condition is now committed and pre-registered (`experiments/jobs.mjs:155–156`, `PREREG_iter03.md:15`), and the paper reports it for own maps *and* for touch-only steering (`tab_radio.tex`, `slugbot.tex:408`). Under all the stresses together the cycle loses about 20 points, but the maps keep their 16–19 point lead over touch alone. That answers my main question from last round, and in the project's favour. The radio is also now run at every swarm size, with the honest result "−4 to −9 points, equivalent only at N = 50".

Everything on the physical side is where it was a round ago:
- No bench measurement.
- No pairing protocol.
- No spatial compass model.
- Same v1 diagrams.

So I ran my two outstanding worries through the sim myself: a position-dependent compass, and broadcast frame size. Both came out in the project's favour (W2, W4). The sim's hardware realism is now good. The path to a build has not moved in five iterations.

## Strengths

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

## Weaknesses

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

## Requests for the next version

1. **One measured number.** Mic-next-to-motors detection rate at 0.5 / 1 / 1.5 m with 0, 1 and 2 touching N20s running. Put it in DESIGN.md and feed it back into `deaf` / `wlisten`.
2. **A spatial compass-field condition** in `CONDS`, alone and inside `combo`, at N = 20 and 50 with 20 seeds. Add a bench task: drive one BNO085 on a cart over the arena floor with the motors running and log heading error against the overhead camera.
3. **A pairing protocol section** in DESIGN.md, with message format, matching rule, ambiguity handling and re-pairing. Count its frames in the airtime figure.
4. **Report airtime as frames/s and max frame bytes** during the slug phase, and rerun `bcast` N = 20 / 50 so `bytesSlug` exists for every size.
5. Fix `:100`, redraw the two diagrams, and fix the "Fig. 4" reference.

## Questions for the authors

1. Under a position-dependent heading error, do own maps still beat touch-only? My runs didn't include that arm.
2. At N = 80 and beyond, what is the largest broadcast frame? Is there a fragmentation rule if it ever passes 250 bytes?
3. What is the robot's mass, and has anyone estimated whether four 50:1 N20s can shove a braked neighbour at the sim's `push` = 0.5?

## Will it fly?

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

## Where this could make money or make noise

1. **Museum or science-centre exhibit (best bet, unchanged).** Starve, pulse, stream, crawl to the light, burst into spores, in about 2–3 minutes. Run it camera-assisted under a controlled lamp with no magnetometer. Missing pieces: auto-docking chargers, kid-proof bumpers, a fixed-length "show mode", and 50 mm-radius robots so 20 fit on about 5 m².
2. **Swarm-robotics teaching kit.** The sandboxed `makeBrain()` plus the contract test is a ready-made "write it in the browser, flash it to the robot" loop. Missing pieces: the C++ port with observation replay (DESIGN.md "Firmware"), a carrier PCB, and a $60–80 variant with microswitch bumpers and no BNO085.
3. **Infrastructure-free cohesion for packed robots (long shot).** The transferable result: a body center that doesn't jump when contacts flicker, whether from remembered membership or plain smoothing, holds a packed group together without positions (`tab_mech`, `oraclelp` vs. `oracleposc`). That idea fits warehouse tote robots in a jam, or modular robots in rubble. The missing piece is still a task the collective wins. Pushing is the obvious one, and it needs the mechanics in W7.

## Small additions with big payoff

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

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 7 | Combined-stress and all-N broadcast runs are in, and channels are honest (my compass-field and frame-size checks pass). Pairing is still free and instant, there are no pushing mechanics, and airtime is quoted as a quiet-time byte average. |
| B2 | Path to a physical build | 5 | The BOM, power and pin plan are coherent and a camera-assisted demo is buildable, but after five iterations there is no bench number, no pairing protocol, the diagrams are still v1, and there is no carrier PCB. |
