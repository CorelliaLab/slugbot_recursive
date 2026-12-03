# Scorecard: iteration 02

Phototaxis baseline, pre-registered dim lamp, broadcast radio, mechanism/biology ablations, equivalence margins

| ID | Owner | Criterion | Reviewer | Final | Postdoc's reason |
| --- | --- | --- | --- | --- | --- |
| A1 | Advisor | Claims match evidence | 7 | **7** | Every overstatement the Advisor cited is confirmed in `slugbot.tex`; the score is consistent with the evidence. |
| A2 | Advisor | Statistical and experimental rigor | 6 | **6** | The non-failing `dimnofit` control, the `posc` confound and the z-fallback (`plot.py:33`) are all confirmed. |
| R1 | Reviewer 2 | Robustness to hostile probing | 4 | **4** | The short-lamp and N = 80 `bcast` probes and the missing occlusion are confirmed; my combined-stress run supports the headline but refutes none of R2's reasons. |
| R2 | Reviewer 2 | Novelty and positioning | 5 | **5** | The missing neighbours are confirmed absent from `refs.bib`. |
| C1 | Champion | Significance of the contribution | 7 | **6** | The score rests partly on dim-lamp "collective sensing" being true; its control steers on a random heading (`v4-relay-cycle.html:264`), so that part is not shown. |
| C2 | Champion | Clarity and narrative | 6 | **6** | The `:159` vs `posc` contradiction and the missing mechanism figure are confirmed. |
| B1 | Builder | Hardware realism of the model | 6 | **6** | The combined-stress loss, free pairing and the fixed-bias compass are confirmed; the refuted N = 20 inference concerns the claim, not the model's realism. |
| B2 | Builder | Path to a physical build | 5 | **5** | No bench data (RESPONSE S5); BOM sums confirmed ($121.31 / $164.07). |
| N1 | Naturalist | Mechanistic fidelity | 7 | **7** | The stalk-share probe reproduces on committed seeds (4% at N = 20, 10% at N = 50); `:79` confirmed. |
| N2 | Naturalist | Biology used for function | 6 | **6** | Refractory −24.3 confirmed; the food arm feeds too briefly to test starvation (first pacemaker 31.1 vs 30.7 s). |
| P1 | Postdoc | Verified soundness | 7 | **7** | See Rubric scores. |
| P2 | Postdoc | Reproducibility and hand-off | 8 | **8** | See Rubric scores. |

**Roll-up:** 6.08 / 10 (Major revision)

| Reviewer | Recommendation |
| --- | --- |
| Advisor | Major revision |
| Reviewer 2 | Reject |
| Champion | Minor revision |
| Builder | Major revision |
| Naturalist | Major revision |
| Postdoc | Major revision |

| Venue bar | Met? |
| --- | --- |
| Frontiers in Robotics and AI (perspective) | no: roll-up 6.08 < 6.5; below floor 5: R1; a Reject recommendation |
| ANTS / DARS (full paper) | no: roll-up 6.08 < 7.5; below floor 6: R1, R2, B2; core < 7: A2, R1, R2; a Reject recommendation |

**Cost:** 5 reviewers + postdoc, ~0.9M subagent tokens; ~920 life-cycle runs (~2.5 h on 4 cores, three container restarts)
