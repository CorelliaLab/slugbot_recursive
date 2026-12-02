# Response to the iteration 00 review (v2 baseline)

*Iteration 01 of the recursive loop. The review being answered is in [`iter_00/`](iter_00/): five reviewers and the Postdoc's meta-review, whose Must/Should/Nice plan (M1–M7, S1–S6) is the to-do list. Numbers below come from `paper/generated/numbers.tex` at this commit. The previous response (v2's answers to v1) is kept at [`iter_00/RESPONSE.md`](iter_00/RESPONSE.md).*

## Must

**M1. Rewrite the headline claims.** Done. "Only shared medium", "prove", "not the maps", "tested hop-count law" and the v1/v2 changelog opening are gone from the abstract, introduction, conclusion, README, AGENTS.md and site. The title is new and names the contribution (contact-built body maps). The abstract now leads with what the data support: maps vs. a touch-only control, an oracle that does not beat them, the 1/T scaling and the hardware conditions the cycle tolerates or needs.

**M2. Map-sensitive slug metrics and a no-map control.** Done.
- `v4slug` measures speed and shape on the largest touching body of slug robots only, and reports that body's share of the swarm (Table 2). Degraded maps (0.25 Hz, 60% loss) now visibly fail: the largest body holds 45% of a 50-robot swarm, against 96% on default maps. Their fragments still move faster (0.40 vs 0.22 of wheel speed), and the paper says so as a warning about speed metrics.
- A touch-only arm (`nomap`: the felt contact direction stands in for the COM, the contact count for the size) runs through the whole life cycle. It succeeds in 1 of 40 runs, against 29 of 40 on maps. Own maps win 28 discordant pairs and lose 0 (exact McNemar p ≈ 7.5e-09); the paired culminated share drops 33.8 points.
- Not done: time to break-up as a separate metric. The body share covers the same failure.

**M3. A one-variable oracle, paired analysis, threshold sensitivity.** Done, and the answer changed the story.
- The main oracle (`oraclepos`) now gives each robot the exact COM of exactly the robots in its own map. Membership, the culmination trigger and the give-up rule are the same as on own maps. The `!obs.oracle` exemption is gone, and both arms culminate when 20% of the robot's own map stands in the light.
- Result: exact positions do not help. 21/40 runs succeed vs 29/40 on own maps (McNemar 12 vs 4, p = 0.077), and the paired culminated share is 5.0 points lower with the oracle (CI −9.1 to −0.9). We report this and say we have no confirmed explanation.
- Two membership oracles show what does matter. The true touching component with no memory scores 3/40 and keeps 39% of the robots that joined. The v2 oracle (slug-stage robots only) scores 19/40.
- Every comparison is paired by (N, seed), using McNemar on success and a paired CI and sign test on culminated share. Table 6 is a threshold sweep: front within 3, 5 or 7 r × culminated share ≥ 0.3, 0.5 or 0.7.

**M4. Refit the scaling law.** Done.
- The free fit gives f* ∝ h^0.54 T^−1.09 (R² 1.00 in logs). By comparison, √h/T scores 0.99, h/T 0.92 and 1/T alone 0.90. N = 35 was added to the grid.
- Loss was varied on held-out points (0% and 40%). With the 1/(1−p) factor, the fit predicts all five held-out knees within 5% on average (worst 9%).
- Partly done: breaking the h–N collinearity. We tried elongated starting blobs at fixed N, but they relax toward round during the warm-up and h barely moves (8.2–8.6 vs 8.3). The paper says the separation is open, and that log N fits as well.
- Not done: bootstrap CIs on individual knees. The grid still uses 5 seeds.

**M5. Life-cycle runs that hardware will break.** Done (Table 7, 20 seeds, N = 20 and 50, paired with the default).
- **Hearing.** Microphones are now deaf above 0.3 r/s (`deaf`), and the brain pauses to listen: it moves for 4 s after each pulse and then holds still until the next wave, and searches in 2 s bursts with 1.5 s pauses. The headline cycle runs with this model. Success out of 20 runs: hearing while driving 17 and 17; deaf with pauses 12 and 13; deaf without pauses 1 and 8.
- **Pairing error** at 1%, 2% and 5% (persistent per contact, wrong IDs drawn from robots within 6 r, messages following the wrong ID) does not change the culminated share beyond its paired CI at either size. The hardware budget sentence is now set from the life cycle, not from map error alone.

**M6. Related work.** Done. BEECLUST (Schmickl et al. 2009), pulse-coupled oscillators (Mirollo and Strogatz 1990), firefly synchronization in robot swarms (Christensen et al. 2009), robot–cockroach aggregation (Halloy et al. 2007) and cooperative localization (Roumeliotis and Bekey 2002) are cited. Each DOI was checked against a web index. "What is new" now names the difference from each neighbour. Not done: *Dictyostelium*-inspired robot aggregation. We could not confirm a specific paper, and we will not cite from memory.

**M7. Per-N claims.** Done. The per-N trend sentence is gone. The paper pools sizes and says 10 seeds per size are too few for a trend.

## Should

- **S1 Lamp realism.** Done, partly. The light sensor has a 60 r (6 m) range, saturating intensity quantized to 8 levels, and a fallback with no information: the last head direction, or a random heading picked at slug onset (the v2 fallback pointed at the lamp). An unlimited-range control is in Table 7. Not done: occlusion by robots and SNR-dependent bearing noise.
- **S2 Restructure.** Done, partly. The new title has no version number, the v1 tail-lag figure moved to an appendix, and the introduction opens on the contributions. The section order is unchanged.
- **S3 Biology.** Done, partly.
  - Spores and stalk lie dormant until they sense food, which is real germination and replaces the timer.
  - Table 3 rows were corrected: group-size regulation "no", pacemakers "first, not fastest", a new "tip keeps signalling: no" row, and germination "yes".
  - Not done: refractory = 0 and food-trigger ablations. They are next on the list.
- **S4 Comms budget.** Done. Sec. 6.2 gives the swarm-level arithmetic and a buildable budget (broadcast changed entries near the knee). `DESIGN.md` has new compass-alignment and radio-airtime sections. The default rate stays at 5 Hz, so the results remain comparable this iteration.
- **S5 Nearby wrong IDs and misrouting.** Done (see M5).
- **S6 Floor area per N.** Not done.

## Other changes

- **Rumor bug.** A robot that is mid-slug no longer adopts a later cycle's stage by rumor. The old rule would have fired in 14 of 40 own-map runs. Runs now last a fixed 600 s, and culmination counts in any cycle.
- **Contract.** The brain receives a frozen whitelist of its own parameters, `BRAIN_P`, with no `n`, loss, pairing error or light range, and the contract test checks this. Gossip is delivered only to sensed contacts, by the paired ID, and messages are deep-copied. Robots start with a 5° compass bias.
- **Tests.** The stage-coverage check now pools the two test seeds, because a mound that forms inside the light culminates in the same step it turns slug.
- **Tooling.** `experiments/rerun_conds.mjs` re-runs selected life-cycle conditions and merges them into the results file.
- **Site and docs.** `site/review.html` is built per iteration (`tools/build_review_page.py NN`). The site abstract, README, AGENTS.md and HOW_TO_REVIEW.md are updated for v3.
- **Not regenerated.** The video and GIFs are still from v2, and the site caption says so.
