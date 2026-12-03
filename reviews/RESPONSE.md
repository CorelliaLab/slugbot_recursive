# Response to the iteration 01 review

*Iteration 02 of the recursive loop. The review being answered is in [`iter_01/`](iter_01/): five reviewers and the Postdoc's meta-review, whose Must/Should/Nice plan (M1–M7, S1–S7, N1–N4) is the to-do list. Numbers come from `paper/generated/numbers.tex` at this commit. The hypotheses for every new experiment were written down before the runs, in [`experiments/PREREG_iter02.md`](../experiments/PREREG_iter02.md), and committed first (commit 026b998). The previous response is kept at [`iter_01/RESPONSE.md`](iter_01/RESPONSE.md).*

## Must

**M1. A lone-robot baseline, and a task the collective must win.** Done for the baseline. The task was attempted, and the collective did not win it.
- The `photo` arm (relay off, every starving robot drives for the lamp; maps still decide slug onset and culmination) is now a `cycle_outcomes` condition at all four N. It culminates 89% of the swarm against 59% on own maps (paired +30.8 points, CI +25.8 to +35.7, all 40 pairs favour it). It succeeds less often (55% vs 72%), because robots arrive one at a time and the first body is small.
- Dim lamp (`cycle_dim`, chosen and pre-registered before running): one photodiode per robot, no bearing, an 8-level gradient across the arena and a drifting per-robot offset. Each slug robot fits a plane to the light levels its map's robots report.
  - H2a holds: the fit matters. 52% culminate with it and 25% without (paired −26.3, CI −38.6 to −14.1).
  - H2b fails: lone run-and-tumble culminates 81% (+29.0 over the body). With white noise its lead is larger.
  - We disclose four single-seed probes run before the design was frozen. The abstract, introduction and conclusion now say plainly that neither benchmark needs the collective.

**M2. A buildable radio budget.** Done.
- A broadcast mode (`bcast`) sends one frame per period holding only the entries not yet sent. It refreshes its own entry every T/2, and the frame is kept by every robot that senses touching the sender and paired its ID.
- At 1 Hz with 8 s lifetimes it costs 11 bytes/s per robot over a life cycle (5 kbit/s for 50 robots), against 318 bytes/s (127 kbit/s) for the 5 Hz per-contact default.
- At N = 50 it is equivalent to the default within the pre-registered ±10 points (paired 90% CI −9 to +1). At N = 20 equivalence is not shown (−15 to +4).
- We kept 5 Hz unicast as the reference default so that all tables stay comparable. The text states what the buildable budget costs.

**M3. Rewrite the claims.** Done.
- Culminated share is the primary endpoint. Pooled own-map success is 40/60 (67%), and "three runs in four" is gone.
- New text gives first-body share (median 26% of N in successful runs) and slugs per run, under "The swarm does not move as one body".
- The memory claim is now backed by single-variable oracles (M4).
- Scaling is described as "sublinear, close to √h, not separable from N", and the h exponent is reported both ways (0.61 on intact bodies, 0.54 averaged over all rates). "Held-out body shapes" and "hop diameter" are gone.
- "Tolerates" now needs a paired 90% CI inside ±10 points; the rows that meet it are marked ≡ in Table 7.
- The arm is called "touch-only steering", and its text says the map still decides slug onset and culmination. Maps are described in a shared compass frame.
- The site's abstract and result captions are regenerated from `numbers.tex` by `tools/build_site.py`.

**M4. Mechanism ablations.** Done (Table `tab_mech`, 40 paired runs each).
- Freshness: the exact-position oracle refreshed at 4 Hz (`oracleposf`) succeeds in 21/40, the same as before, so freshness does not explain the oracle results.
- Contact only: the exact-position oracle restricted to map members currently in contact (`oracleposc`) collapses to 2/40 (−27.5 points).
- Remembered membership: the true touching component remembered for T = 4 s (`oraclewin`) recovers to 23/40, against 3/40 with no memory.
- Entry lifetime: 1, 2 and 8 s cost 6.2, 4.0 and 7.7 points against the 4 s default.
- So the map supplies a body that includes robots not touching right now, and a second of memory is enough. We still cannot explain why own maps edge out every exact-position oracle by about 5 points.
- Not done: a membership oracle with a matched give-up timeout. The give-up rule already uses the oracle's own count in every arm.

**M5. Biology ablations.** Done.
- Refractory 0 s costs 24.3 points (11/40 succeed), and the first slug forms twice as late. 1 s costs 3.8 points.
- Starting with food (`food0` = 3) changes nothing (+0.8). Feeding is therefore now part of a reported number.
- Sec. 5 cites the refractory result.

**M6. Related work.** Done. Added:
- Berdahl et al. 2013 (emergent sensing)
- Winfield and Nembrini 2012 (emergent beacon taxis in a wireless-connected swarm)
- Baldassarre et al. 2007 (coordinated motion of connected s-bots)
- Aragues et al. 2012 (distributed centroid estimation)
- Parhizkar et al. 2020 (*Dictyostelium* models on Kilobots)

Each DOI was checked on a publisher or repository page. "What is new" now names the difference from each, including the phototaxis result.

**M7. Hygiene.** Done.
- `plot.py` with no arguments rewrites `numbers.tex` from scratch. A partial run, or a full run with a skipped part, keeps old numbers and warns; the stale `\fail*`, `\jumps*` and `\mig*` macros are gone.
- `knee()` logs dropped cells (none this run).
- h is measured at the fastest rate, where the body is intact, and the exponents have seed-bootstrap 95% intervals: h 0.58–0.64, T −1.08 to −1.04. The paper notes these cover seed noise only.
- `DESIGN.md`: line 1 now says v3; the "well within ESP-NOW" sentence and the hop-count-law sentence are fixed.
- New `experiments/run_ckpt.mjs` makes life-cycle sweeps resumable after container restarts.

## Should

- **S1 Compass and stress rows.** Done.
  - Compass bias of 15° and 30°, at N = 20 and 50, 20 seeds each.
  - The Builder's rows at N = 50: 1 Hz unicast with T = 8 s, a 30 r lamp with 30° noise, and 15% pairing error.
  - 30° compass bias costs 6 to 8 points. The short, noisy lamp costs 13 points at N = 50.
  - Not done: spatially correlated compass disturbance.
- **S2 Neighbour-motor deafness.** Done (`deafnb`). It costs 4 to 6 points, and is not shown harmless.
- **S3 Restructure.** Partly done. Sec. 7 now leads with the paired control and the baseline, but the section order is unchanged.
- **S4 Equivalence margins.** Done for TOST with a ±10-point margin: 11 of 32 comparisons meet it. Not done: Holm correction and a stratified (CMH) check.
- **S5 Bench sheet.** Not done (no hardware). `DESIGN.md` now lists the hearing bench test.
- **S6 Floor area.** Done: 0.9 m² per robot, about 18 m² for 20 robots. The 9 m² camera arena holds about 10.
- **S7 Table 3.** Done. New rows: fastest pacemaker wins "no", tip leads the slug "no", fates set in the mound "no", and stalk cells die "no (revive)". Not done: reporting the realized stalk fraction.

## Nice

N1 (a registered N = 200 knee), N2 (a per-body arrival metric), N3 (COM jump magnitudes and a wave trace at refractory 0) and N4 (a hearing figure) were not done.

## Other changes

- `cycle_outcomes` gained the `photo` arm. The 20-seed default rows in `cycle_robust` were re-run to record airtime, and they reproduce the committed values exactly.
- The contract and determinism tests pass.
- The video and GIFs are still from v2.
