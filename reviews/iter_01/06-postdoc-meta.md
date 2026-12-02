# The Postdoc — Meta-review of "Slugbot: Body Maps Built from Contact Steer a Robot Swarm Through a Slime-Mold Life Cycle"
**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

## The short version

This round the reviewers split more widely than last time: one Reject (Reviewer 2), three Major (Advisor, Builder, Naturalist) and one Minor (Champion). The split is less deep than it looks. All five accept the central comparative result: maps beat touch-only steering, 29/40 against 1/40, with 28 vs 0 discordant pairs. I recomputed this from `cycle_outcomes.json` and got the same answer: McNemar p = 7.45e-09, paired culminated share −33.8 points (t-CI −40.4 to −27.2). The engineering also holds up again:
- `node experiments/test_contract.mjs` prints "all contract checks passed", including the negative control (47 s, on a writable copy).
- `test_determinism.mjs` passes 3/3.
- `python3 experiments/plot.py` on a copy regenerates `paper/generated/` byte for byte (`diff -rq` is empty).
- After `node experiments/record.mjs`, `plot.py teaser waves snap` reproduces the three recorded figures byte for byte.

I re-checked every probe the reviewers ran: the summary statistics from their committed scratch rows, plus one fresh rerun of each probe. All of them hold. Two of them change what the paper can claim:

1. **The benchmark does not need the collective.** Reviewer 2's lone-phototaxis arm (relay off; starving robots drive at the lamp) culminates 87.2% of a 50-robot swarm, against 60.4% on own maps, over the same 10 seeds. The paired difference is +26.8 points (t-CI +16.4 to +37.2), and the median first culmination comes at 63 s against 143 s. I reran seed 11 and got the row exactly (culminated 0.80, front 6.86 r).
2. **The headline runs at a rate the paper calls unbuildable, and the 0.54 exponent depends on how h is measured.**
   - At 1 Hz the N = 50 cycle drops from 8/10 to 5/10 successes (3–0 discordant; −11.8 points, CI −23.4 to −0.2).
   - If h is taken at the top rate instead of averaged over broken-up bodies, the h exponent moves from 0.54 to 0.61.

None of this touches maps-vs-touch. It does mean rewording the abstract's memory, √h and "tolerates" sentences, and finding a task the collective must win.

## Where the reviewers agree

- **Maps vs touch-only is real and paired** (Advisor Strengths, Champion S1, R2 Summary).
- **The memory mechanism is a hypothesis, not a finding** (Advisor W1, R2 W5, Champion Request 4).
- **The scaling contribution is overstated.** "Tested on held-out body shapes" (`slugbot.tex:69`) contradicts Sec. 6.4, and h is confounded with N (Advisor W4, R2 W9).
- **"Tolerates" is a failed rejection, not an equivalence** (Advisor W5, R2 W8; same 9/20 vs 12/20 example).
- **The 5 Hz default is unbuildable, and the buildable budget was never run in a life cycle** (R2 W3, Builder W2; both probed it).
- **Success mostly means recruitment plus several small bodies** (Champion W1, R2 W7, Naturalist W5).
- **DESIGN.md and the site disagree with the paper** (Advisor W6; Builder W3 and R2 Q5 on DESIGN.md:150 vs :152, :169).
- **The lamp is still easy** (R2 W4, Builder W6).

## Where they disagree, and who's right

1. **Reject, Major or Minor?** Major. R2's phototaxis probe is correct and serious for ANTS/DARS: a non-collective controller beats the showcase on its own endpoint. But the paper's *claims* are comparative, and it already admits "a lone robot gets there faster" (`slugbot.tex:365`). The probe forces an experiment and a reframing; it refutes no stated result. The Champion's Minor ("mostly about how results are stated") does not survive the phototaxis and 1 Hz numbers.

2. **Is `nomap` a clean one-variable control (Champion S1) or a mislabelled strawman (R2 W6)?** Both are right about different things. The code changes only `C` and `cnt` (`v4-relay-cycle.html:255`), so it is a one-variable *steering* ablation. Slug onset, the culmination trigger (`m.esh`, `:260`) and give-up (`:250`) still read the map, so "no map" in Table 5 and the README is mislabelled. Call it "touch-only steering". R2's point about untuned Eq. 1 constants is fair but secondary. I confirmed that the single `nomap` success (N = 35, seed 44) is a degenerate run: every map-steered arm succeeds on it, the first culminating body is 2 robots, and `maxSlugs` = 0.

3. **What explains the oracle results?**
   - Reviewer 2 hypothesised that `oraclepos` loses because departed members drag the COM. The Champion's `posc` probe removes exactly those members from the COM, keeping the count. I checked the patch in `/tmp/scratch1-champion/repo` and reran N = 35, seed 55 exactly. It is far worse: 2/20 against 17/20 on own maps, −26.0 points (t-CI ±7.7; the Champion's ±7.2 is a z-interval), retention 0.45 against 0.91. **The Champion is right that this refutes R2's hypothesis in its simple form.**
   - The Champion overreaches in saying it "turns a hypothesis into a mechanism". It is one scratch variant, and the Advisor's freshness confound (map at `maphz` 4 Hz vs oracle every step) is untested.
   - The Advisor's `ttl` = 1.5 s probe gives 6/8 against 8/8 and culminated 0.55 against 0.65, with retention 0.92. It is consistent with `posc`: briefly lost members must stay in the COM, and 1.5 s still bridges most gaps. The probes agree. The paper still needs the matched experiments.

4. **"Built only from contact": false (R2 W2, critical) or acceptable?** R2 overstates it. The abstract says "Robots also hear click pulses, see a lamp and read a compass" (`slugbot.tex:52`), so the compass is not hidden. The substance is right, though. Every edge bearing uses the shared compass frame, and no life-cycle arm stresses it. The Builder's run at 15° bias (N = 20) gives 7/10 against 6/10. That is encouraging, but it is one N and 10 seeds. Fix the wording ("contact graph in a shared compass frame") and add the arm. This is major, not critical.

5. **1 Hz: does the cycle survive?** R2 (N = 50, `ttl` 4) finds 8→5/10, −11.8 points. The Builder (N = 20, `ttl` 8) finds 6→5/10, −3.0 ± 17.8. Both are correct, and I recomputed both from their rows. They differ in N and in lifetime, and the lifetime is what the 1/T law says should compensate. Neither tested the budget as proposed: broadcast, changed entries only, 1–2 Hz, 8 s, at N = 50. That is the experiment.

6. **Light range: no-op (R2) or binding (Builder)?** Both are correct. At N = 20, unlimited range has 0 vs 0 discordant pairs over 20 seeds. At N = 50 it gives 18/20 against 13/20 (1 vs 6 discordant; culminated +6 ± 5). I confirmed R2's geometry: the farthest point of the N = 20 arena is 50.5 r from the lamp, inside the 60 r range.

7. **Multiple slugs: overclaim (Champion) or normal biology (Naturalist)?** Both are right. The fix is the same: report per-body arrival and first-body share next to the pooled criterion.

## Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes with negative control | A, C | Confirmed | Ran on a writable copy: "all contract checks passed", 47 s. Determinism 3/3 PASS. |
| `plot.py` regenerates `paper/generated/` byte for byte | C | Confirmed | `diff -rq` empty. Teaser, waves and snapshot figures are also byte-identical after `record.mjs`. |
| Maps vs touch 29 vs 1, 28–0, p = 7.5e-9, Δ −33.8 | A, C, R2 | Confirmed | Python on `cycle_outcomes.json`. |
| Oraclepos 21/40, 12 vs 4, p = 0.077, Δ −5.0 (−9.1 to −0.9) | A, C | Confirmed | t-CI −9.2 to −0.7 (t vs z). |
| Lone phototaxis 7/10, culminated 87.2% vs 60.4%, +26.8 (16–37), first culmination 63 vs 143 s, 8/10 at 7 r | R2 | Confirmed | Recomputed from `probe_rows.jsonl`. Patch read (`:240`, one line). Seed 11 rerun matches exactly. |
| 1 Hz: 5/10 vs 8/10, 3–0, −11.8 (−23.5 to −0.1) | R2 | Confirmed | Recomputed. Seed 66 rerun matches exactly. |
| `failNoArrOnlyOwn` = 0, so "arrival never fails on its own" | R2 | **Stale** | That macro is not written by current code. Deleting `numbers.tex` and rerunning `plot.py` drops it. From current rows: 1 own-map run fails only on arrival. The point survives in weakened form. |
| N = 20 arena entirely within 60 r; nolightlimit 0 discordant at N = 20 | R2 | Confirmed | 50.5 r by arithmetic; 0 vs 0 from `cycle_robust.json`. |
| `nomap` success is a degenerate run, same in all map arms | R2 | Confirmed | N = 35, seed 44: success in default, nomap, oracle, oracleslug, oraclepos; body 2, `maxSlugs` 0. |
| `ttl` = 1.5: 6/8 vs 8/8, culminated 0.55 vs 0.65, retention ≈ 0.92 | A | Confirmed | `probe_ttl15.txt` against the committed rows (all 8 succeed). |
| h averaged over all rates; exponent 0.61 when h is taken at 4 Hz; N = 50, T = 2, h 4.1 vs 8.0 | A | Confirmed | `jobs.mjs:118-124`. My refit: 0.542 (all rates) vs 0.612 (top rate); h at 0.25 Hz 4.06 vs 7.99 at 4 Hz. |
| Site still carries v2 claims (`index.html:128,132,133`) | A | Confirmed | Read the lines ("55% … 70%, within the noise", "hop-count law", "as fast as with an oracle"). |
| `\scaleRtwo`, `\scaleSlope` stale; `write_numbers` merges old macros | A | Confirmed | `plot.py:572-582`. A clean run drops 31 macros. Only `\waveT` is used in the tex, and `record.mjs` regenerates it. |
| First-body median ≈ 0.23; five under 0.10; 6/40 first body ≥ 50%; 18–0 at ≥ 20%, 10–0 at ≥ 33% | C | Confirmed (median 0.257) | Five ≤ 0.10 counts one run at exactly 0.10. |
| Fresh SEEDS20 own maps 6/10 and 5/10; pooled 40/60 | C | Confirmed | The 20 overlapping rows are identical; the 20 fresh ones give 11 successes. |
| `posc` 2/20, −26.0, retention 0.45 | C | Confirmed | Recomputed from `posc.jsonl`. Seed 55 rerun matches exactly. |
| Stress runs at N = 20: ref 6, radio 1 Hz/8 s 5, light 30 r/30° 6, compass 15° 7, pairing 15% 5; Δ −3.0 ± 17.8, −7.5 ± 20.2, −9.0 ± 14.5 | B | Confirmed | `out_20.json`. The ref rows equal the committed rows exactly. CIs are z-based. |
| Refractory 0 s: N = 35 5/10, −20 pts (9/10 worse); N = 50 2/10, −25 (8/10 worse); 1 s mild | N | Confirmed | Recomputed from `out_*.txt`. N = 50, seed 11, `refr` 0 rerun matches exactly. "First slug" times are means (224, 194 s); medians are 180 and 185 s. |
| Fates chosen at stage 4 from map position | N | Confirmed | `v4-relay-cycle.html:145-150`. |

## Does the response hold up

- **M1** partly: paper, README and AGENTS.md are clean, but `site/index.html:128,132,133` still carries v2 claims (RESPONSE says the site was cleaned), and new overstatements appeared at `slugbot.tex:52,69,380`.
- **M2** holds (Table 2: body share 0.45 vs 0.96, speed 0.400 vs 0.216 at N = 50); the arm is mislabelled "no map".
- **M3** holds numerically; the oracle also differs in freshness (Advisor W2).
- **M4** reproduces (held-out 5%/9%), but the h definition shifts the exponent by 0.07 and knees have no CIs.
- **M5, M7, S5, contract (`BRAIN_P`)** hold. **M6** partly (`refs.bib:278-323`; Dicty-robotics, taxis, consensus centroid missing).
- **S1** partly (range no-op at N = 20, no occlusion); **S2** partly; **S3** germination holds, ablations not run; **S4** partly (DESIGN.md:152 contradicts :150); **S6** not done.

## What to ignore (for now)

- **A full 802.11 collision model**; a simple broadcast mode is enough. **30 seeds per robustness row** (R2 Req 7); equivalence margins at 20 seeds fix the wording.
- **Hormone-inspired robots** (R2 W10) and the **museum, kit and PCB routes** (Builder): later.
- **Naturalist Borrows 2–5** (frequency competition, early fates, ratio regulation, interior crawling). Keep them as open questions. Borrow 1, body-level gradient sensing, is the exception: it is the most promising way to answer M1 below.
- **The Table 2 L/W outlier at N = 20** (Advisor W9). Use a median and move on.
- **The video and GIFs from v2.** The site already says so.

## The revision plan

### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | Commit R2's `photo` arm as a `cycle_outcomes` condition (all 4 N, paired). Then add one task variant where a lone robot fails, chosen before running it. Options: a lamp too dim or too shallow for one 8-level sensor (Naturalist Borrow 1: gossip intensity, fit the gradient across the map), occlusion by robots, or lamp range fixed at about 0.5× the arena length at every N. Report own maps against phototaxis and touch-only on it | M–L | R2 W1, W4; C W5; N Borrow 1 | A table where own maps beat lone phototaxis on culminated share with a paired CI, or the abstract says plainly that this benchmark does not need the collective |
| M2 | Add a broadcast radio mode (one frame per robot per period, changed entries only, heard by all contacts). Run 1 Hz / 8 s at N = 20 and 50, 20 seeds, as Table 7 rows. Make it the default if it holds within a stated margin | M | R2 W3; B W2 | Headline numbers either come from a budget DESIGN.md says a radio can carry, or the abstract says they need 5 Hz unicast |
| M3 | Rewrite the abstract, conclusion and contributions. Use culminated share as the primary endpoint (59% vs 25%). Change "three runs in four" to the pooled 40/60. Report first-body share and slugs per run. Write "one candidate explanation" for memory, "sublinear, exponent 0.54–0.61, confounded with N" for scaling, and "no loss larger than X points" for tolerance. Rename "no map" to "touch-only steering". Describe the maps as "contact graph in a shared compass frame". Drop "held-out body shapes". Generate the site captions from `numbers.tex` | S | A W1, W3–W6; R2 W2, W6, W8, W9; C W1, W2 | `grep -n "three runs in four\|held-out body\|memory carries\|tolerates" paper/slugbot.tex` is empty, and `site/index.html` contains no hand-typed result |
| M4 | Mechanism ablations, paired, 10 seeds × 4 N: a `ttl` sweep (1, 2, 4, 8 s); oraclepos held at 4 Hz; the Champion's `posc`; a touching-component oracle with a T-second membership window; a membership oracle with a matched give-up timeout | M | A W1, W2; R2 W5; C Req 4 | The memory sentence cites a single-variable result, or stays labelled as a hypothesis |
| M5 | Commit the refractory ablation (0, 1, 4 s) and one food-on run (`food0 > 0`) to `cycle_outcomes`, and cite it at `slugbot.tex:168` | S–M | N W1; N2 | Table 4 or 5 has at least two biology ablation rows besides the relay |
| M6 | Related work: emergent taxis of connected swarms, swarm-bot coordinated phototaxis, consensus-based centroid estimation, *Dictyostelium*-inspired robot aggregation. Find each through a library or index search, not from memory. State the delta against each, especially against the phototaxis neighbours, given M1 | S–M | R2 W10; A red pen | Each is cited with a checked DOI, and "What is new" names the delta |
| M7 | Hygiene that keeps every number true. On a full run, `write_numbers` must not carry over stale macros (purge `\scaleRtwo`, `\scaleSlope`, `\fail*`, `\jumps*`, `\mig*`). `knee()` must log dropped cells. Measure h on the intact body (top rate) and add seed-bootstrap CIs on the exponents. Fix DESIGN.md lines 1, 152 and 169 | S | A W4, red pen; B W3; my check | Deleting `numbers.tex`, then running `record.mjs` and `plot.py`, reproduces the committed file exactly |

### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | Life-cycle compass arms (15° and 30° bias, plus spatially correlated disturbance). Put the Builder's four stress rows at N = 50, 20 seeds, into Table 7 | M | R2 W2; B Req 3 | Table 7 has compass rows at both N |
| S2 | Neighbour-motor deafness: deaf if any touching robot drives faster than 0.3 r/s | S | B W4; R2 W11 | One Table 7 row |
| S3 | Restructure: maps vs touch vs oracles directly after Sec. 6.1; v1-era material to an appendix; drop "not a result" and the iteration footer for the ANTS version | M | C W3, W6 | The first results section is the paired control |
| S4 | Equivalence margins (TOST) for "tolerates" rows; note Holm on the six comparisons; a stratified (CMH) check by N | S | A W5, W7, W10; R2 W8 | Every "tolerates" has a stated margin |
| S5 | One bench sheet: Velostat force curve, braked-mecanum push test, click detection with own and neighbours' motors running | M | B W1, Req 1 | Any measured number in DESIGN.md |
| S6 | Floor area per N in metres; reconcile the camera arena | S | B W5 | The build plan names a room |
| S7 | Table 3 rows: slug coordination "no", frequency competition "no", stalk death "no (revives)"; report realized stalk fraction | S | N W2–W4, W7 | Table matches code |

### Nice

- N1: Register an N = 200 knee prediction, using h measured on the intact body, before running it. Effort S–M.
- N2: Per-body arrival metric (share of bodies that reach the lamp). Effort S.
- N3: COM jump magnitudes (C Q3) and a wave trace at `refr` = 0 (N Q1). Effort S.
- N4: Promote the three-level hearing result to a figure (A red pen). Effort S.

## Reframing the story

**One-sentence claim.** *"A body map gossiped only along the contact graph, in a shared compass frame, lets a robot swarm keep together through a slime-mold life cycle: steering on it raises the culminated share from 25% to 59% over touch-only steering, exact positions do not improve it, and what it supplies is membership that survives brief losses of contact. We measure what it costs in message rate and pairing error, and we test it against a lone-robot baseline on a task where one robot's sensor is not enough."*

**Framing that survives Reviewer 2.**
- Lead with the paired control and the "memory, not geometry" contrast, labelled as hypothesis until M4 lands.
- Say up front that on the open-lamp benchmark a lone phototaxing robot does better. Then show the task where the body wins (M1). If no such task is found, the paper is an honest perspective about a primitive, not a demonstration that the life cycle is useful.
- Name the compass and the radio as part of the design, and run the headline at a buildable radio budget.
- Report the refractory ablation alongside the relay ablation. Two borrowed mechanisms that bite is a better biology story than one.

**Distance to each venue.**
- *Frontiers perspective.* Close once M3, M6 and M7 are done. Those are text and hygiene changes, a few days' work.
- *ANTS/DARS.* Far until M1 and M2 come back. R1 cannot reach 7 while a non-collective baseline wins the benchmark.

## Note to the author

Every reviewer probe reproduced to the row, which is your doing. The flip side is that the repo now tells you unambiguous things, and two of them are uncomfortable. On this benchmark, a robot that just drives at the lamp does better than the slug. And the cycle has only been shown at a radio rate you yourself say cannot be built.

Don't argue with either. Commit the phototaxis arm as a control, and design the task the body has to win. The Naturalist handed you the obvious candidate: a gradient too shallow for one sensor, read across the map. Run the broadcast budget. If both go your way, you have an ANTS paper. If they don't, you have an honest perspective with the best reproducibility I've reviewed.

Do the cheap things this week (abstract, site, stale macros, DESIGN.md:152), and commit the Naturalist's and Champion's probes under your own scripts.

## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| P1 | Verified soundness | 6 | No code bug moves maps-vs-touch, but verified contradictions move headline sentences: the h exponent shifts 0.54→0.61 with its definition, "three in four" is 40/60 on all seeds, "held-out shapes" is false, the site contradicts the paper, and stale macros persist. |
| P2 | Reproducibility and hand-off | 7 | Contract and determinism tests pass, and plot.py plus record.mjs regenerate tables, numbers and figures byte for byte; but write_numbers keeps stale macros, clean regeneration silently needs record.mjs, the site is hand-typed and SCORES.md (cited by AGENTS.md) is absent. |

## Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | 6 | Confirmed: site contradictions, untested memory claim in abstract, "held-out body shapes", h-definition shift. |
| A2 | Statistical and experimental rigor | 7 | 7 | Paired tests and failing controls verified; knife edge, freshness confound and 5-seed knees confirmed as stated. |
| R1 | Robustness to hostile probing | 4 | 4 | Phototaxis (+26.8 pts) and 1 Hz (8→5/10) probes both reproduced; the stale-macro and compass overstatements are not enough to lift it. |
| R2 | Novelty and positioning | 5 | 5 | Five neighbours added (refs.bib:278-323); taxis, swarm-bot phototaxis, consensus centroid and Dicty-robotics still missing. |
| C1 | Significance of the contribution | 7 | 6 | The verified phototaxis arm beats the showcase life cycle on its own endpoint, and the first body is a median 26% of N; the claim "steer a swarm" is not yet strong and true. |
| C2 | Clarity and narrative | 7 | 7 | Structure complaints confirmed; prose and generated tables are clear. |
| B1 | Hardware realism of the model | 6 | 6 | Stress runs reproduced; 5 Hz unicast default and own-motor-only deafness confirmed. |
| B2 | Path to a physical build | 5 | 5 | DESIGN.md:150/152/169 contradictions confirmed; no bench data. |
| N1 | Mechanistic fidelity | 7 | 7 | Food-gated germination and stage-4 fate assignment confirmed in code. |
| N2 | Biology used for function | 5 | 5 | The refractory probe reproduces (−20 to −25 pts) but lives only in scratch; the repo still ablates only the relay. |
| P1 | Verified soundness | 6 | 6 | See Rubric scores. |
| P2 | Reproducibility and hand-off | 7 | 7 | See Rubric scores. |
