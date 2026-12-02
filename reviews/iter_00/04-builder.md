# The Builder — Review of "Slugbot v2: a touch-first robot swarm that starves, relays and migrates like a slime mold"

**Reviewer:** 4 · The Builder · **Recommendation:** Major revision · **Confidence:** 4 / 5

*My recommendation is about readiness for the real world, not whether the paper would pass academic review. I build small robots, firmware and cheap sensor boards. I skipped the math I couldn't follow and checked what I could run or count.*

## Summary

The pitch: 10–80 wheeled robots, about 200 mm across, with a Velostat bumper ring, an ESP32-S3, mecanum drive, two microphones, a compass and four light sensors. They go through a slime-mold life cycle (starve, click-relay aggregation, gossip maps, a slug crawling to a lamp, stalk and spores). Every decision goes through one sandboxed `makeBrain()`, and the hardware doc (`hardware/DESIGN.md`) plus BOM (`hardware/bom.csv`) say it can be built for $121 per robot (camera-assisted) or $164 (decentralized). Compared with v1, the hardware doc is much cleaner: pins, power, battery protection, encoders and tag size are all fixed. The simulation now models a pairing error, message loss, compass drift, clock skew and a thin skin. That is the right direction.

Nothing has been built or bench-tested, though. Three channels in the sim are still easier than the hardware will be: hearing while driving, radio airtime, and light direction. In a quick experiment, when I made robots deaf while moving, which is what DESIGN.md itself prescribes, the full life cycle went from 5/10 to 0/10 successes. Two physical-scale problems are also not stated anywhere: the floor area the sim's density implies, and how much hand-wiring 50 robots take.

## Strengths

1. **The BOM adds up and has sources.** I summed `bom.csv`: core lines come to $121.31 and decentralized extras to $42.76 ($164.07 total), matching DESIGN.md:3 and :163. Rows are marked estimate or quoted with a date (DESIGN.md:5).
2. **The pin plan is sane.** Touch mux on ADC1 (DESIGN.md:111) because ADC2 dies under Wi-Fi. Strapping, USB and PSRAM pins are avoided (:110). The RGB-LED pin difference between v1.0 and v1.1 DevKitC boards is handled (:109). Encoders stay in full quadrature thanks to the MCP23008 (:94). This is the kind of detail that saves a week.
3. **Battery safety is now taken seriously.** Protected packs or a 2S protection board, a firmware cutoff as a second layer, and a series switch (:75). Charging logistics are worked out (:76).
4. **Firmware architecture is right.** A pure behavior core ported from `makeBrain()`, with the observation struct as the firmware's input and replay tests (:120), plus a watchdog stop at 300 ms (:131). The sensing contract table (paper Table 1; AGENTS.md) is effectively an interface spec for the sensor drivers. Industry teams would recognise this as good practice.
5. **The sim has a named "number the hardware must hit".** Pairing error is swept (paper Sec. 6.3, Fig. 4) and turned into a target of about 1% (`slugbot.tex:261`). That is how you write a spec for a bench test.
6. **The comms budget is usable.** The hop-count knee says a 50-robot slug needs about 0.90 Hz of touch messages (`numbers.tex:33`, `\kneeFiftyFour`). The default of 5 Hz is therefore about 5× over-provisioned, which gives room on airtime (see W2).
7. **Run time fits the battery.** Committed `cycle_outcomes.json` gives mean time to spores of 125–210 s simulated (I computed it per condition). That is minutes, against an estimated 50–80 min of battery (DESIGN.md:71), so endurance is not the bottleneck.

## Weaknesses

1. **[critical] The sim hears clicks while driving; the hardware plan says it can't.** In `observe()` (`sims/v4-relay-cycle.html:359`), every robot within `hear` of a click gets a clean bearing, whatever its speed or rotation. DESIGN.md:114 and :177 say to "run click detection while the wheels are stopped or slow", because four N20 gearmotors sit a few centimetres from two MEMS mics. The brain never stops to listen, though: streaming robots drive at full `P.v` (brain lines in the stage-1 block, `r=[bx,by,P.v,0]`). I added one parameter in a scratch copy, so that `pulse=null` when the robot's last speed is above 0.05 r/s, and ran the committed `v4cycle` at N = 50 on the same 10 seeds:

   | Condition (N=50, 10 seeds) | Success | Joined a slug | Mean slug onset |
   | --- | --- | --- | --- |
   | Default (reproduces committed 5/10) | 5/10 | 0.62 | 69 s |
   | Deaf while moving | **0/10** | 0.30 | 371 s |

   The paper's headline life cycle depends on a hearing ability that the hardware document explicitly does not provide. The fix is probably a brain that pauses to listen (stop-and-go chemotaxis). That has to be designed and measured. It can't be assumed.
2. **[major] Radio airtime is not modelled, and "well within ESP-NOW's throughput" (DESIGN.md:148) counts one robot, not the swarm.** The sim delivers each message to touching neighbours only, with independent 10% loss per link (`v4-relay-cycle.html:385`). Its byte count is per neighbour, i.e. unicast (`m.bytes+=n*(...)` in the gossip block). In the hardware, every ESP-NOW frame from every robot shares one 2.4 GHz channel. At the default rate: 10.8 kB/s × 50 robots ≈ 540 kB/s ≈ 4.3 Mbit/s of payload on one channel. That is several times the ~1 Mbit/s default ESP-NOW PHY rate (from memory). Broadcasting once instead of unicasting divides this by the mean contact count (~4–5), which is still near 1 Mbit/s. Running at the 0.9 Hz knee, a higher PHY rate, and sending only changed entries would make it work. None of that is in the design, though, and the loss in the sim should grow with N and with simultaneous senders rather than being i.i.d. The radio pairing traffic (W4) adds load on top.
3. **[major] Light is a free compass to the goal.** `light.dir` is the true lamp bearing plus 10° Gaussian noise at *any* distance, and intensity is a clean 1/(1+(d/5)^4) (`v4-relay-cycle.html:361`). Four phototransistors on a cap 100 mm up (DESIGN.md:86, :143) won't give that. Room lighting swamps the signal at several metres, neighbours of the same height shade a low lamp inside a packed slug, and floor reflections fool it. Bearing noise needs to depend on SNR (distance, ambient), with occlusion by other robots, before the slug-to-lamp result can be called hardware-realistic.
4. **[major] Radio pairing at ~1% error has no mechanism.** The paper sets 1% as the target (`slugbot.tex:261`). My paired runs show why it matters: success goes from 5/10 at 0% to 4/10 at 1% and 2/10 at 5% (N = 50, same seeds; directional only at n = 10). The `pairerr` condition is coded in `jobs.mjs:122` but never run in the committed cycle sweep (`run_sweeps.mjs:37` lists only default/oracle/slowcomms/norelay), so the paper's life-cycle numbers all assume perfect pairing. The described mechanism, "I felt contact on sector k at time t" (DESIGN.md:154), matches contact *onsets*. In a mound, most contacts are persistent and many start together during aggregation, so onset matching is exactly where pairing gets ambiguous. Nobody has said how a persistent contact is re-confirmed. The active-handshake option (wiggle or blink) is the honest answer, but it costs time, and the sim doesn't charge for it.
5. **[major] The floor area isn't stated, and it's a gym.** `build()` uses 90 r² per robot (`v4-relay-cycle.html:345`). At r = 100 mm, N = 50 needs an 8.5 × 5.3 m arena and N = 80 needs 10.7 × 6.7 m. The camera arena in DESIGN.md:55 is 3.8 × 2.4 m, which holds only about **10** robots at sim density. The build plan says "twenty or more make a visibly teardrop-shaped slug" (:186). So the first demo either packs robots denser than the sim (untested) or needs a much bigger room, plus a camera that resolves a 60–80 mm tag over 8+ m. At ~4.4 mm/px that tag is under 20 px, which is the v1 tag-size problem again.
6. **[major] Zero bench data.** `skin`, `tnoise`, `tthr` and `brake` are all guesses (DESIGN.md:181). Mecanum "braked pushability" sets how a slug crawls (`brake:0.25`, `v4-relay-cycle.html:281`, used in the pushing loop at :391). Velostat drift over 1,000 bumps is unknown. This was Builder item 12 in the v1 review and is still "declined for now" (RESPONSE.md, plan item 12). A Velostat sector and a load cell is an afternoon's work and about $30.
7. **[major] A shared compass frame is assumed but not designed.** Every robot starts with `yb:0` (`v4-relay-cycle.html:348`), i.e. a perfectly shared North, and the maps depend on it (`slugbot.tex:240`). A BNO085 gives a shared frame only through its magnetometer. That sensor sits on a robot with four magnet-encoder N20 motors, next to other robots with the same, possibly over a rebar floor. Credit where due: I gave each robot a fixed random heading offset (σ = 15°) and the cycle still succeeded 5/10 (not seed-paired, because the patch shifts the RNG stream). So static offsets of that size look tolerable. Offsets that change as robots press together are untested, and DESIGN.md never asks for magnetometer calibration or says whether game-rotation-vector or rotation-vector mode is used.
8. **[minor] Hearing in a crowd.** The sim returns the bearing of the *nearest* click only (`:359`). In a wave, several neighbours click within the same 0.3 s delay window, and indoor reverberation from a piezo buzzer is long. With a two-mic baseline of ~150 mm, bearing resolution degrades badly off-axis. The constant `bnoise` of 10° is optimistic away from broadside.
9. **[minor] Assembly does not scale as specced.** "No custom PCB", one hand-wired protoboard per robot with two drivers, mux, expander, buck and dividers (DESIGN.md:85, :90). That's fine for three robots. For 50 it is a few hundred hours of soldering (my estimate) and a reliability problem: loose wires in robots that ram each other all day. The diagrams are still the v1 ones with the wrong pins (DESIGN.md:13, :94).
10. **[minor] Food "smell" has no hardware** (DESIGN.md:144). The cycle sweeps start starved (`food0: 0`, `jobs.mjs:119`), so this doesn't touch any headline number. The feeding stage is sim-only, and the paper should say so.

## Requests for the next version

1. A "listen while stopped" rule in the brain (stop, listen for a window, go), with the cycle sweep re-run under a deaf-while-moving sensor model. Make this the default once DESIGN.md:114 says so.
2. A shared-channel radio model: per-frame airtime, a PHY rate, and collision loss rising with the number of senders in range. Report aggregate bits/s for the swarm, not per robot. Set the default message rate near the measured knee.
3. Add `pairerr` (1%, 5%) to the committed cycle sweep (the condition already exists in `jobs.mjs:122`) and report it in Sec. 7.
4. A light sensor with distance- and ambient-dependent noise and occlusion by robots, or replace the lamp with a modulated IR beacon (see below) and model that.
5. State the floor area per N at r = 100 mm. Either test a denser arena or change the build plan's room and camera.
6. One bench sheet: force vs. ADC per sector, 1,000-bump drift, pushability of a braked mecanum robot, and click detection range and bearing error with motors running and stopped.
7. A carrier-PCB plan (even a two-layer board) before anyone builds more than five robots.

## Questions for the authors

1. How does radio pairing re-identify a contact that has persisted for 60 s? What exactly is matched?
2. Which BNO085 fusion mode gives the shared frame, and how is magnetometer distortion from the robot's own motors and from neighbours handled?
3. What lamp, at what height, in what ambient light, gives a 10° bearing at 8 m on four phototransistors?
4. With the knee at 0.9 Hz, why is the default 5 Hz?
5. Where will a 50-robot, 45 m² run happen, and what tracks it?

## Will it fly?

| Component | Verdict | Why |
| --- | --- | --- |
| Chassis, mecanum, N20s, DRV8833 | Yes | Standard parts with 4.7× speed headroom (DESIGN.md:17). Pushability is unknown. Small plastic-roller mecanum wheels slip and wear under constant shoving, so budget spares. |
| Velostat bumper ring | Probably, with work | Cheap, but drifts and creeps. The baseline-tracking plan is right. Keep the microswitch fallback ready; I'd start with it. |
| Power and battery | Yes | Budget is reasonable and protection is required. A cycle takes minutes, not hours. |
| ESP32-S3 + ESP-NOW | Yes for 10, unproven for 50 | Airtime on one shared channel (W2). |
| Contact pairing at ~1% | Unknown, highest risk | No mechanism for persistent contacts (W4). |
| Microphones + buzzer relay | Not as simulated | Must stop to listen. The sim with that constraint fails (W1). |
| BNO085 shared compass | Plausible after calibration | Static offsets look tolerable (my run). Dynamic distortion is unmeasured. |
| Phototransistor lamp-finding | Optimistic | Range, ambient light and occlusion (W3). |
| Camera oracle | Fine for ≤ 10 robots | Arena and tag resolution don't scale (W5). |
| Hand-wired protoboards ×50 | No | Needs a carrier PCB. |

Bottom line: a 3–10 robot camera-assisted demo of the touch rules (build steps 1–4) can start next week with this BOM. The decentralized 50-robot life cycle can't yet. Hearing while driving, airtime, pairing and light are each a real engineering project.

## Where this could make money or make noise

1. **Science-museum and outreach exhibit (best near-term bet).** A table of 15–20 robots that eat, starve, pulse, stream and crawl to a light is a great piece of public engagement, and the LED colours already tell the story. It needs: the camera-assisted build (honest and robust), a smaller robot (r ≈ 50 mm) so 20 fit on a 2 × 1.5 m table, autonomous charging, and bumpers that survive kids. Small additions: a charging-dock design, an "attract mode", and a 30 s cycle preset.
2. **Teaching kit for swarm and bio-inspired robotics courses.** The sandboxed `makeBrain()`, browser sims and C++ port path make a good curriculum: students write a brain in the sim and flash it to a real robot. It needs: a carrier PCB, a $60–80 robot (drop the BNO085 for a cheaper IMU and drop mecanum for differential drive plus a turntable bumper, if the rules allow), and the replay test shipped.
3. **Self-reconfiguring cluster for logistics or inspection (long shot).** The "map from touch only, no infrastructure" idea is relevant to robots packed in tight spaces (warehouse totes, pipe or duct crawlers) where RF and vision are poor. Nothing here shows a task yet (open question 8). Showing a collective push or transport through clutter would be what gets industry to call.

## Small additions with big payoff

1. **Stop-to-listen in the brain** (W1). It is probably a few lines and decides whether the headline survives hardware.
2. **Modulated IR beacon instead of a lamp.** A 38 kHz IR LED array plus 4–8 TSOP-style receivers per robot gives bearing that is robust to ambient light, for a few dollars, and it's a standard industry trick (from memory of common practice). It also doubles as the dispersal-site marker.
3. **One aggregate-airtime line in the sweep output** (swarm kbit/s at the chosen rate). Cheap, and it settles W2 one way or the other.
4. **A carrier PCB** with the DevKit socket, two DRV8833s, the mux, the expander, the buck, the battery sense and JSTs. About $5 per board at volume (from memory of typical fab pricing). It turns 50 robots from a soldering marathon into an afternoon of assembly.
5. **A one-sector bench video** (Velostat force curve plus a braked-mecanum push test) on the project site. It's the single most convincing thing for a hardware audience.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| B1 | Hardware realism of the model | 5 | Many imperfections are modelled well (pairing, loss, drift, skin), but hearing while driving is free and removing it drops the cycle from 5/10 to 0/10; airtime and light range are also unrealistic. |
| B2 | Path to a physical build | 6 | The BOM, pin plan, power and build plan are credible for a 3–10 robot start, but there is no bench data, no pairing mechanism, the arena for N ≥ 20 is unstated and large, and 50 hand-wired robots aren't a plan. |
