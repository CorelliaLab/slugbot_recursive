# Scorecard: iteration 00

Baseline: slugbot v2 imported unchanged from slugbot_redux. Caveat: the reviewers' snapshot still contained site/review.html with the v2 reviews, so they were not fully blind to them.

| ID | Owner | Criterion | Reviewer | Final | Postdoc's reason |
| --- | --- | --- | --- | --- | --- |
| A1 | Advisor | Claims match evidence | 5 | **5** | Kept: every supporting claim (only-shared-medium wording, paired −9.7 pt culmination gap, h^0.54 fit) confirmed against the repo. |
| A2 | Advisor | Statistical and experimental rigor | 5 | **5** | Kept: McNemar 7 vs 1, threshold re-score 17/22/22, 5-seed knees without CIs, unswept p all confirmed. |
| R1 | Reviewer 2 | Robustness to hostile probing | 5 | **5** | Kept: the "tautological arrival" sub-claim is overstated (arrival is marginal, not impossible), but the score rests on confirmed points (blind speed metric reproduced at 0.25 Hz, global lamp, two-variable oracle). |
| R2 | Reviewer 2 | Novelty and positioning | 4 | **4** | Kept: BEECLUST, pulse-coupled oscillators and cooperative localisation are confirmed absent from refs.bib; the delta is "the combination". |
| C1 | Champion | Significance of the contribution | 6 | **6** | Kept: the contact-gossip map is a citable primitive, but its benefit is not yet shown by a metric that can fail. |
| C2 | Champion | Clarity and narrative | 6 | **6** | Kept: changelog structure and the v1 Fig. 2 in the lead position confirmed. |
| B1 | Builder | Hardware realism of the model | 5 | **5** | Kept: deaf-while-moving 5/10 → 0/10 reproduced; global lamp and unmodelled airtime confirmed. |
| B2 | Builder | Path to a physical build | 6 | **6** | Kept: BOM totals and arena arithmetic confirmed; no bench data, no pairing mechanism. |
| N1 | Naturalist | Mechanistic fidelity | 7 | **7** | Kept: relay cleared at slug onset, timer germination and fixed pacemaker period all confirmed; deviations are mostly named. |
| N2 | Naturalist | Biology used for function | 5 | **5** | Kept: only the relay is ablated; outcome runs start starved (`food0: 0`) confirmed. |
| P1 | Postdoc | Verified soundness | 4 | **4** | No code bug, but three confirmed contradictions move headline sentences: the speed metric rises with worse maps, the paired map cost of −9.7 pts contradicts "not the maps", and the cycle fails 0/10 without hearing on the move. |
| P2 | Postdoc | Reproducibility and hand-off | 8 | **8** | Contract and determinism tests pass, plot.py regenerates every number byte for byte, AGENTS.md is complete; minor: the knee() drop is silent, and the pairerr condition is coded but never committed. |

**Roll-up:** 5.50 / 10 (Major revision)

| Reviewer | Recommendation |
| --- | --- |
| Advisor | Major revision |
| Reviewer 2 | Reject |
| Champion | Major revision |
| Builder | Major revision |
| Naturalist | Major revision |
| Postdoc | Major revision |

| Venue bar | Met? |
| --- | --- |
| Frontiers in Robotics and AI (perspective) | no: roll-up 5.50 < 6.5; below floor 5: R2, P1; a Reject recommendation |
| ANTS / DARS (full paper) | no: roll-up 5.50 < 7.5; below floor 6: A1, A2, R1, R2, B1, N2, P1; core < 7: A1, A2, R1, R2; a Reject recommendation |
