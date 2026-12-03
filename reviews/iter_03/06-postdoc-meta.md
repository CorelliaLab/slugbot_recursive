# The Postdoc — Meta-review of "Slugbot: Body Maps Gossiped Along Contacts Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

## The short version

Recommendations: one Reject (Reviewer 2), two Major (Advisor, Builder), two Minor (Champion, Naturalist). The authors ran most of last round's plan, pre-registered it, and printed the verdicts that went against them. Every committed number I recomputed matches. On a writable copy I deleted `numbers.tex` and ran `record.mjs` (17 s) then `plot.py`, and `diff -r` against the committed `paper/generated/` and `paper/figures/` came back empty. `test_contract.mjs` prints "all contract checks passed" (1 min 14 s), and `test_determinism.mjs` passes all three rows.

I checked every reviewer probe against its saved output and reran rows of most. All hold. Three findings shape the plan:

1. **The text did not get the fixes the response says it got.** Last round's own M1 done-criterion (`grep -n "only from contact\|second or more\|not part of any reported\|senses collectively\|hardware-honest" paper/slugbot.tex`) still hits `:100`. The rewording dodges the grep at `:52` ("from physical contact alone"), `:69` ("does sense the gradient collectively") and `:93` ("by contact alone"). `:159` still credits membership, and `\iterNo` is still `02` (`:29`).
2. **The headline contrast replicates, but the headline level and the mechanism table do not yet stand on held-out seeds.** Own maps vs touch-only is −33.8 on the original seeds and −32.7 on held-out seeds. Own maps culminate 59% on the tuning seeds and 51% on held-out ones (unpaired drop 8.0 points, z = 2.66). Every effect in `tab_mech` under about 10 points rests on the original seeds only.
3. **The consensus confound in the dim-lamp controls is real in the code, but agreement alone does not explain the result.** I ran the control the Advisor asked for: every slug robot gets one shared random heading per run, so the slug agrees with itself but has no information. On 30 paired runs it culminates 12.5%, against 53.3% for the plane fit (paired +40.8 ± 11.6). The pooled-reading claim survives the confound. The size of the `dim − dimind` gap may still include some coherence.

The paper is now a careful, honestly bounded mechanism study. It still needs a channel pass (occlusion, deafness while turning, pairing) and a task the collective must win before a full-paper venue will take it.

## Where the reviewers agree

- **The response overclaims its text fixes** (Advisor W1, R2 W5, Champion W4, Naturalist W6, Builder W5). Confirmed by grep above. Also: the site still says "body maps built only from contact" and "share nothing but contact … no shared map" (`site/index.html:7`, `:78`), and `AGENTS.md:83` says `oraclelp` "works as well as" `oraclewin`, which the paper's own scorecard calls "not shown".
- **The abstract's airtime is a whole-run average.** It says "about 11 bytes/s per robot" (`\bytesBcastFifty`, `:52`) (Advisor W6, R2 W3, Builder W4). Committed `bytesSlug` under broadcast is 79.4 B/s at N = 35 and 83.0 at N = 80 (maximum 173), and the N = 20 and 50 rows lack the field.
- **The held-out-seed experiment is the round's best work** (Advisor S1, Champion S2), deflated oracle gap (−5.0 → −0.7) included.
- **The lone robot wins both lamps, and the paper says so** (all five).
- **There is still no bench data and no pairing protocol** (Builder W1/W3, R2 W4). RESPONSE says S1 and S2 are "Not done".
- **Structure and multiplicity are unchanged** (Champion W2, Advisor W11, R2 W10). S4 is "Not done", and there is no Holm correction.

## Where they disagree, and who's right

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

## Checking the reviewers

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

## Does the response hold up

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

## What to ignore (for now)

- R2's MAC/collision model: at 0.96 frames/s and ≤161 B, one ESP-NOW channel is not the bottleneck.
- R2's "tautological secondary endpoint" as grounds to reject: the primary endpoint already shows the lone robot winning. One sentence on `tab_thresh` suffices.
- Builder: museum, kit, carrier PCB, pushing mechanics (until a pushing task exists).
- Naturalist Borrows 2–6 as new mechanisms. Borrow 1 is the task item below.

## The revision plan

### Must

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

### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | Re-lead on the mechanism: a forest plot of paired Δ (oracle ladder, held-out, `nomaplp`, broadcast, combo, dim controls) as the first results figure; Sec. 4 "Lessons" and the per-N success figure to an appendix | M | C2, C1 | The first results figure is the forest plot |
| S2 | Pairing-protocol section in DESIGN.md (message, matching rule, ambiguity, re-pair) with its frames counted in airtime. Commit the Builder's compass-field condition (`yfa`/`yfs`) alone and inside `combo`. Fix "Fig. 4" (`DESIGN.md:167`) and redraw the v1 diagrams | M | B2, B1 | A DESIGN.md section and a Table 7 row |
| S3 | **Human-only:** the $30 mic-next-to-running-N20 test (Builder Request 1). B2 cannot rise past 5 without one measured number | M (one afternoon) | B2 | A CSV in `hardware/` |
| S4 | Holm across the pre-registered family; a CMH or stratified estimate for the three headline contrasts; drop the vacuous +0 ± 0 row from the "11 of 32" count; state the verdict rule (CI or point estimate) | S | A2 | A column in the scorecard |
| S5 | Feeding: report from the existing `feed` runs that the first pacemaker is a never-fed robot on the lamp side while food remains, plus the share of fed robots that join a slug. Add the time-compression note at `:501` and one sentence that stalk and spores change no endpoint | S | N1, N2 | One paragraph and a table row |
| S6 | Slug-size distribution at N = 80 and 120 (R2's fragmentation), as a reported limitation | S (10 min) | R1, C1 | One figure or table |

### Nice

- **N1.** Pre-registered N = 200 `photo` vs own maps prediction. Effort S–M.
- **N2.** Lens / differential-thrust arm next to `dim` (Naturalist Borrow 6). Effort S.
- **N3.** A signalling slug tip to recruit stragglers (Borrow 2). Effort M.
- **N4.** `ltau` matched to the time to cross one level, per gain. Effort S.

## Reframing the story

**One-sentence claim.** *"A deforming contact collective needs a body estimate that persists through flickering contact: smoothing each robot's own touch recovers about half of what is lost without one, and body maps gossiped between touching robots in a shared compass frame recover the rest (59% vs 41% vs 25% culminate; the map-vs-touch gap replicates on held-out seeds), while a lone robot still reaches the lamp better on every task tried so far."*

Lead with the oracle ladder and the two layers; the life cycle is the testbed. Pooled light is the second finding, defensible once the agreement-only control is committed. Say "touch-first, compass-referenced", never "from contact alone". M1–M3 and M6–M8 make a strong perspective; a full paper needs M4 and M5, and M5's outcome decides it.

## Note to the author

Your numbers are trustworthy: I regenerated everything from scratch and nothing changed. Your text is not yet: "Done" sits next to wording still in the abstract. Let a script check the response.

You have better news than you claimed: a slug that agrees on a random heading culminates 12%, and the map beats a smoothed touch-only arm by 18 points. Put both in.

Then fix the channels R2 found. Occlusion is what makes a lone robot's job hard, and that is where the task the collective must win lives.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| P1 | Verified soundness | 6 | No code bug and every committed number recomputes, but the abstract carries a run-average airtime about 7× below slug phase, a tuning-seed headline (59% vs 51% held out), and four wordings RESPONSE says were removed. |
| P2 | Reproducibility and hand-off | 8 | Contract and determinism tests pass and a clean `record.mjs` + `plot.py` run regenerates generated/ and figures byte-identically; AGENTS.md is current except `:83` and the 11 B/s figure, and the snapshot has no git history to verify pre-registration timing. |

## Final score vector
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
