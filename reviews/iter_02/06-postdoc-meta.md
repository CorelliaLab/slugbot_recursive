# The Postdoc — Meta-review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

## The short version

The recommendations are the same as last round: one Reject (Reviewer 2), three Major (Advisor, Builder, Naturalist) and one Minor (Champion). This time the authors did the experiments the plan asked for, pre-registered them, and reported the ones that went against them. Every number I recomputed matches. The pipeline now meets last round's M7 done-criterion exactly. I deleted `numbers.tex`, ran `node experiments/record.mjs` and then `python3 experiments/plot.py`, and both `paper/generated/` and `paper/figures/` came out byte-identical (`diff` empty). The contract test prints "all contract checks passed" (45 s), and `test_determinism.mjs` passes.

I checked every reviewer probe against its committed rows and reran one row of each. All of them hold. Three findings change the plan:

1. **The dim-lamp "collective sensing" result has a control that cannot fail** (Advisor W1). In `dimnofit`, slug steering is `g0=m.light||(P.gfit&&m.grad)||m.hd||m.rh` (`v4-relay-cycle.html:264`). `m.light` is null in dim mode (`:204`), and `m.hd` starts as null (`:136`) and is never reset, so the slug steers on the random `m.rh` drawn at slug onset (`:144`). H2a therefore compares using light with ignoring it. It does not compare pooled sensing with individual sensing.
2. **"The cycle runs at 1 Hz broadcast" holds at one size out of three.** Reviewer 2's N = 80 probe gives −14.0 points (t-CI −25.6 to −2.4), with 9 of 10 pairs worse. At N = 20 equivalence is not shown. The abstract (`slugbot.tex:52`) does not hedge.
3. **The headline survives combined hardware stress, which is better news than the Builder concluded.** I ran touch-only steering under the Builder's combined stress, on the same 20 seeds. Own maps still win by +16.2 ± 12.0 points at N = 20 and +18.5 ± 5.3 at N = 50, in 10–2 and 19–1 pairs.

The paper is a sound, honestly bounded mechanism study in a life-cycle title. ANTS/DARS still needs a task the collective wins and results at buildable settings; a Frontiers perspective is a text pass away.

## Where the reviewers agree

- **Maps against touch-only steering is real.** Culminated share is 59% vs 25%, paired −33.8 (t-CI −40.4 to −27.2), 28:0 discordant pairs (Advisor, Champion, R2). I recomputed this.
- **The lone robot wins both lamps, and the paper says so** (all five). `photo` is +30.8 (t-CI +25.6 to +35.9), with 40/40 pairs higher. `dimphoto` is +29.1.
- **Membership that outlasts contact is the best mechanism result**, but the wording overreaches. "A second or more" (`:417`) is contradicted by `ttl1`: −6.2, CI −11.5 to −0.9 (Advisor W3, Champion W6).
- **The text has gone stale in places.** The feeding sentence at `:402` (Advisor W8, Champion W4, Naturalist W3). The "Runaway breakaways" lesson at `:159`, set against `posc` (Champion W2, R2 W3). "Built only from contact" at `:63` and `:417` (R2 W5).
- **The tuning and development-seed confound is open** (Advisor W5, R2 W3, Champion W3). `grep -in tun` finds nothing in RESPONSE, the paper or AGENTS.
- **There is still no bench data** (Builder W2; Advisor red pen; RESPONSE S5 "Not done").

## Where they disagree, and who's right

1. **Reject, Major or Minor?** Major. R2's probes are all correct, but they show that the paper lacks a *function*, and the paper already concedes that in its abstract. They refute no stated comparative result. The Champion's Minor rests partly on H2a being "genuine collective sensing", and that does not survive item 2.

2. **Is H2a collective sensing?** The Champion (S3) and Naturalist ("the right single-variable control") say yes. The Advisor says it is not shown. **The Advisor is right**: see the code trace above. The `dimnofit` slug steers on a random heading. Its slugs still reach the lamp front in 13/20 runs, but succeed in only 5/20. The fit beats having no light information. Whether pooling beats each robot's own temporal gradient inside the slug is untested.

3. **Do combined stresses erase the map's advantage?** The Builder's combined rows reproduce exactly (`combo` N = 20 seed 11: culminated 0.65; N = 50 seed 22: 0.42). Their deltas match: −18.8 ± 15.3 and −20.0 ± 7.9. But the Builder's inference that "at N = 20, the map's advantage over touch alone is roughly gone" compared stressed maps with *unstressed* touch-only. Paired and both stressed, the advantage holds at both N (my numbers above). **The Builder's measurement is right and the inference is wrong.**

4. **Why do own maps beat the exact-position oracle by about 5 points?** The Advisor and R2 say tuning. The Champion says development seeds. The Champion's seed split reproduces: across the 13 arms, the mean Δ is −5.9 on seeds 11–110 against −0.1 on 121–220. The default itself is luckier on the original seeds (0.56 vs 0.47 at N = 20). The fresh-seed `oraclepos` reproduces too: −1.6 ± 7.7, n = 20, and seed 132 reran exactly.

   On the original seeds *at the same two N*, however, `oraclepos` is −4.4 ± 6.8. Neither interval excludes zero, so the probe cannot separate the two explanations. Neither side is shown right. Plan item M5 tests both.

5. **What does `posc` isolate?** The Champion says membership. The Advisor says membership plus COM jitter. R2 says a leash on a controller fitted to stale members. The code (`:421`) keeps the count `K` but averages the COM over the touching subset, so the Advisor's confound is real. All three readings fit the data. M6 separates them.

6. **Is the radio settled?** The Builder is right about payload (combined runs use 10–11.5 B/s at N = 50). R2 is right about scope (N = 80). The abstract is not.

## Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes; determinism passes | A, R2 | Confirmed | Writable copy: "all contract checks passed" (44.7 s); determinism PASS (23.8 s) |
| `plot.py` regenerates `paper/generated/` exactly | A | Confirmed, and stronger | Normal run: identical. Clean run (delete `numbers.tex`, `record.mjs`, `plot.py`): `numbers.tex` and all figures identical. `build_site.py` reproduces `site/index.html` |
| `dimnofit` steers on a random heading | A | Confirmed | `v4-relay-cycle.html:136,144,204,264-265` |
| `\robSeeds` = 10 printed for a 20-seed table | A | Confirmed | `plot.py:618` computes it in `tab_dim()`; `numbers.tex:386`; `pdftotext`: "Table 9 reruns the cycle … with 10 seeds" |
| ttl1 −6.2, ttl8 −7.7, both CIs exclude 0; ttl1 = ttl2 = 22/40 | A, R2 | Confirmed | Recomputed from `cycle_mech.json` |
| Airtime is a 600-s mean | A | Confirmed, partly | `jobs.mjs:193` divides by `T`. But 318 B/s for the default is the same window, so "11 vs 318" is like for like. Only the "several Mbit/s" sentence (`:269`) mixes windows |
| CIs fall back to z beyond n = 10 | A | Confirmed | `plot.py:8,33` |
| Short-lamp `photo` +14.0, 7/10 vs 3/10, 9 of 10 pairs | R2 | Confirmed | `probe_rows.json`; t-CI +2.2 to +25.8 (bootstrap 4.2 to 23.2). The `lampnoisy` rerun equals the committed rows |
| `bcast` N = 80: −14.0, 2/10 vs 6/10 | R2 | Confirmed | t-CI −25.6 to −2.4 |
| At 3 r, own maps 2/40 vs photo 16/40 | R2 | Confirmed | `tab_thresh.tex` |
| No occlusion; turning in place does not deafen | R2 | Confirmed | No `occlu` in the sim; `u.v` adds 0.01·\|ω\| (`:434`) vs `deaf` 0.3 |
| Modular-robot and aggregate-programming neighbours uncited | R2 | Confirmed | No Funiak, Beal, Bachrach, Turgut, Olfati or Bjerknes in `refs.bib`; Gilpin appears only on M-Blocks |
| Frame sizes 41–71 B (max 301 B) | R2 | Not checked | No output was saved |
| AI listed as author | R2 | Confirmed as fact | `slugbot.tex:35`. The venue policy is from memory and unverified |
| `posc` 2/40, `win` 23/40, `posf` = `pos` (−1.5 ± 4.6) | C, A | Confirmed | Recomputed |
| Seed split −5.9 vs −0.1; fresh `oraclepos` −1.6 | C | Confirmed, weaker than presented | Matched-N comparator −4.4 ± 6.8 (see above) |
| Combined stress −18.8 / −20.0; 5/20 and 2/20 | B | Confirmed | Recomputed; two rows reran exactly |
| "Map advantage roughly gone at N = 20" | B | **Refuted** | My paired, stressed touch-only arm (40 runs, 3 min 14 s): +16.2 ± 12.0 / +18.5 ± 5.3 |
| 0.96 contact onsets per robot per second | B | Not checked | — |
| Realized stalk share about 8%, often zero | N | Confirmed on committed seeds | Naturalist's `probe.mjs` with seeds 11–88: N = 20 gives 4/90 (4%), zero in 5/8 runs; N = 50 gives 10/100 (10%), zero in 0/4. Dispersal counts match committed `culminatedFrac` |
| Food arm barely feeds | N | Confirmed | First pacemaker 31.1 s vs 30.7 s |
| `:79` first-pacemaker-wins credited to the organism | N | Confirmed | `slugbot.tex:79` vs Table 3 |

## Does the response hold up

- **M1. Holds.** `photo` is committed at 4 N. The dim lamp was pre-registered, and H2b's failure is reported. But H2a's control is weak (see above).
- **M2. Overstated.** "Done" holds at N = 50. N = 20 is not shown, N = 80 fails (R2), and the abstract does not hedge.
- **M3. Mostly holds.** Left: "built only from contact" (`:63`, `:417`, title), "no map" row labels, `:93` framing, "hardware-honest" (`:71`), `\robSeeds`.
- **M4. Holds numerically.** "A second of memory is enough" is contradicted by `ttl1`. The matched-timeout oracle was not done.
- **M5. Refractory holds** (−24.3, 20:2). Food is reported, but it does not test starvation, and `:402` contradicts it.
- **M6. Partly.** Five references were added. The DOIs cannot be checked offline. Modular-robot and aggregate-programming neighbours are missing.
- **M7. Holds exactly** (my clean run).
- **S1, S2, S6 hold; S3 partial; S4 partial** (TOST 11/32 confirmed; no Holm or CMH); **S5 not done.**
- **S7. Partial.** The realized stalk share was not reported, and it is 4–10%.
- **Pre-registration:**
  - H1 holds. H2a holds but cannot fail. H2b failed and was reported.
  - H3: the outcome is split (equivalent at N = 50, not shown at N = 20). The abstract picks the favourable branch.
  - H4: holds on culminated share. On success, ttl1 = ttl2. The ttl8 loss was unpredicted and is not flagged.
  - H5 holds.
  - H6 is applied in Table 7 but not at `:374` ("a few points at most").
  - Commit 026b998 cannot be checked: the snapshot has no `.git`.

## What to ignore (for now)

- PHY-level 802.11 modelling; state frames per second (Builder W5).
- Museum, kit, PCB, IR-beacon and optical-heading routes (Builder).
- Naturalist Borrows 3–4 as mechanisms; report the stalk share now, regulate later.
- 30-seed robustness rows; 20 seeds with TOST is adequate.
- The video and GIFs.

## The revision plan

### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | **Text truth pass.** (a) Compute `\robSeeds` in `tab_robust()` and assert macro = row denominators. (b) Delete or soften `:402`. (c) Change `:417` to "about 4 s; 1 s and 8 s each cost 6–8 points (CIs exclude 0)". (d) Abstract and conclusion: "1 Hz broadcast is within 10 points at N = 50, not shown at N = 20, and loses at N = 80". (e) Remove "built only from contact" (title, `:63`, `:417`). (f) Fix `:79`, `:93`, `:159` (reconcile with `posc`) and the "no map" labels. (g) Change "hardware-honest" to "hardware-motivated". (h) Replace "The body senses collectively" (`:357`, contribution 3) with "the slug uses pooled readings". (i) Report the realized stalk share (mean, share of runs with zero) from a committed script instead of "front 20%" (`:190`, Table 3, `AGENTS.md:61`). (j) Fix `CITATION.cff` (it still says v2). | S (1 day) | A1, C2, N1, P1 | `grep -n "only from contact\|second or more\|not part of any reported\|senses collectively\|hardware-honest" paper/slugbot.tex` is empty; the `make check` assertion passes |
| M2 | **Dim-lamp controls that can fail, plus a steepness axis.** Pre-register first. Arms: `dimind` (inside the slug, each robot steers on its own temporal gradient; maps unchanged) and `dimperm` (plane fit on light levels permuted across map members). Sweep gradient steepness (3 levels, with `ltau` matched to the time to cross one level, Naturalist Borrow 1) for `dim` vs `dimind` vs `dimphoto`. N = 20 and 50, 20 seeds | M (about 1 h compute) | A2, C1, N2, R1 | `tab_dim` has `dimind` and `dimperm` rows, and the collective-sensing sentence cites `dim − dimind` with a paired CI, or is withdrawn |
| M3 | **Headline at buildable settings.** (a) `bcast` at N = 20, 35, 50 and 80, 20 seeds. (b) A "realistic hardware" row (the Builder's combo) for own maps *and* touch-only at N = 20 and 50. Commit the Builder's combo script and my nomap rows. (c) `nomap`, `oraclepos`, `oracleposc` and `oraclewin` under `bcast` at N = 50 | M (about 2 h) | R1, B1, A1 | Table 7 has the combo rows paired with touch-only; the abstract's radio sentence quotes the 4-N result |
| M4 | **A task one robot cannot solve, chosen before running it.** Add light occlusion by robots (a real channel fix in its own right, R2 W6). Then pre-register either an occluded lamp or a site that counts only while k ≥ 3 robots hold it (Naturalist Borrow 5). Compare against a *fully* lone `photo` (no map-based onset or culmination) and a BEECLUST arm. N = 50 and 80, 20 seeds | L | R1, C1, R2, N2 | A paired CI for own maps vs the best lone baseline is reported either way, and the abstract states the outcome |
| M5 | **Tuning and seed confound.** State in the Methods how the Eq. 1–2 constants, T and the refractory period were chosen, and on which seeds. Rerun `default`, `oraclepos`, `oraclewin` and `nomap` on seeds 121–220 at all 4 N (160 runs), and declare 121–220 held out | S–M (about 40 min) | A2, R1, C1 | Open question 3 is answered or labelled a possible tuning artifact; `tab_mech`'s key rows exist on held-out seeds |
| M6 | **Membership vs smoothing.** Add `oraclelp` (touching component, no memory, COM low-pass filtered with τ = 4 s) and a matched-timeout membership oracle | S–M | A2, R2 W3, C1 | The mechanism sentence names which of membership, smoothing or leash survives |
| M7 | **Positioning.** Contact-only modular-robot localization, Pebbles/Miche, aggregate programming/field calculus, Turgut et al. heading sharing, consensus centroid estimation, and Bjerknes et al. emergent taxis, each found via a library search, not from memory. State the delta | S–M | R2 | Each is cited with a checked DOI; "What is new" names the delta |

### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | One bench measurement. B2 cannot rise without it. The $30 mic-next-to-motors test (Builder W2) | M | B2 | Any measured number in DESIGN.md |
| S2 | Pairing protocol spec (onset + bearing + sector), with its traffic in the airtime figure. Plus a spatially smooth compass field (10–20°) in the sim | M | B1, B2 | DESIGN.md section and one Table 7 row |
| S3 | Statistics: t-quantiles for every n; Holm across the paper's comparisons; CMH or a stratified estimate by N; a pre-registration scorecard table (H, test, result, verdict) | S | A2 | Table in the paper |
| S4 | Restructure (Champion fixes 1–3): lead with maps vs touch vs oracles, a mechanism figure, and a forest plot of paired Δ; v1 material to an appendix | M | C2, C1 | The first results figure is the forest plot |
| S5 | A real feeding test (enough food for several hunger thresholds, patches running out unevenly; report where the first pacemaker appears) | S–M | N2 | One Table 4 row and one sentence |
| S6 | Slug-phase and peak airtime for `bcast` at N = 50 | S | A1, B1 | `:269` uses one window |

### Nice

- **N1.** Pre-register an N = 200 `photo` vs own maps prediction (the trend runs 44.5 → 19.5). Effort S–M.
- **N2.** Lens / differential-thrust arm (Naturalist Borrow 2). Effort S.
- **N3.** Check the venue authorship policy for AI collaborators. Effort S.
- **N4.** Per-body arrival metric; wave trace at `refr` = 0. Effort S.

## Reframing the story

**One-sentence claim.** *"A body map gossiped only between touching robots, in a shared compass frame, holds a deforming robot collective together because it supplies membership that outlasts brief loss of contact, not because it is accurate: with it, 59% of a swarm completes a slime-mold life cycle against 25% with touch-only steering, an advantage that survives combined hardware stresses, while a lone robot still reaches the lamp better on every task we have tried."*

- **Lead with the mechanism.** The life cycle is the testbed. This is the Champion's framing, and it matches what the evidence supports.
- **Do not call H2a collective sensing until M2 lands.**
- **Frontiers perspective:** M1 plus S4 gets there.
- **ANTS/DARS:** needs M2–M5, and realistically a positive M4. If M4 is negative, the honest mechanism paper is still publishable at a workshop or as a perspective.

## Note to the author

The project reproduces to the last digit, even from a deleted `numbers.tex`. The weak spots are in the prose, and in controls that could only succeed.

Your `dimnofit` slug steers on a coin flip, so beating it shows only that light helps. Use the lone robot's rule inside the slug as the control, and you will learn whether pooling pays.

There is also good news you have not claimed: the map advantage survives all the Builder's stresses at once. Put that row in Table 7.

Then do the one experiment that decides the venue. Make occlusion real, pre-register a task one robot cannot finish, and report whatever it says.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| P1 | Verified soundness | 7 | Every headline number and probe reproduced exactly and no bug moves a headline number, but confirmed text contradictions remain (wrong seed count, 20% stalk vs 4–10% realized, the unhedged 1 Hz abstract claim, and a collective-sensing claim whose control cannot fail). |
| P2 | Reproducibility and hand-off | 8 | Tests pass, and a clean delete-and-regenerate reproduces `numbers.tex`, all figures and the site byte for byte. Missing: a macro-vs-table assertion (the `\robSeeds` bug), committed scripts for the reviewer probes, and an up-to-date `CITATION.cff`. |

## Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 7 | 7 | Every overstatement the Advisor cited is confirmed in `slugbot.tex`; the score is consistent with the evidence. |
| A2 | Statistical and experimental rigor | 6 | 6 | The non-failing `dimnofit` control, the `posc` confound and the z-fallback (`plot.py:33`) are all confirmed. |
| R1 | Robustness to hostile probing | 4 | 4 | The short-lamp and N = 80 `bcast` probes and the missing occlusion are confirmed; my combined-stress run supports the headline but refutes none of R2's reasons. |
| R2 | Novelty and positioning | 5 | 5 | The missing neighbours are confirmed absent from `refs.bib`. |
| C1 | Significance of the contribution | 7 | 6 | The score rests partly on dim-lamp "collective sensing" being true; its control steers on a random heading (`v4-relay-cycle.html:264`), so that part is not shown. |
| C2 | Clarity and narrative | 6 | 6 | The `:159` vs `posc` contradiction and the missing mechanism figure are confirmed. |
| B1 | Hardware realism of the model | 6 | 6 | The combined-stress loss, free pairing and the fixed-bias compass are confirmed; the refuted N = 20 inference concerns the claim, not the model's realism. |
| B2 | Path to a physical build | 5 | 5 | No bench data (RESPONSE S5); BOM sums confirmed ($121.31 / $164.07). |
| N1 | Mechanistic fidelity | 7 | 7 | The stalk-share probe reproduces on committed seeds (4% at N = 20, 10% at N = 50); `:79` confirmed. |
| N2 | Biology used for function | 6 | 6 | Refractory −24.3 confirmed; the food arm feeds too briefly to test starvation (first pacemaker 31.1 vs 30.7 s). |
| P1 | Verified soundness | 7 | 7 | See Rubric scores. |
| P2 | Reproducibility and hand-off | 8 | 8 | See Rubric scores. |
