# Scorecard: iteration 03

Truth-pass items missed; held-out seeds, dim controls, mechanism retraction landed. Postdoc B1 7->6 (no lamp occlusion, turning not deafening).

| ID | Owner | Criterion | Reviewer | Final | Postdoc's reason |
| --- | --- | --- | --- | --- | --- |
| A1 | Advisor | Claims match evidence | 6 | **6** | Every Advisor claim checked holds (unfixed wordings, 59 vs 51, F = 0.27, slug-phase airtime); no change. |
| A2 | Advisor | Statistical and experimental rigor | 7 | **7** | Pre-registered paired held-out design confirmed; the consensus confound weakens less than claimed (agreement-only control 12.5%), offset by unreplicated `tab_mech` and the steepness verdict that should be "not shown". |
| R1 | Reviewer 2 | Robustness to hostile probing | 5 | **5** | No occlusion, turning does not deafen, `pairerr` 0 by default, and the airtime understatement are all verified. |
| R2 | Reviewer 2 | Novelty and positioning | 5 | **5** | Bjerknes still missing and no BEECLUST arm confirmed; the "generic smoothing" objection is partly refuted by the 18-point map advantage over `nomaplp`, but that arm is not in the paper. |
| C1 | Champion | Significance of the contribution | 6 | **6** | The Champion's two-layer probe reproduces exactly; the significance is real but uncommitted, and the lone robot wins both tasks. |
| C2 | Champion | Clarity and narrative | 6 | **6** | Structure unchanged (S4 not done) and stale sentences confirmed at `:69`, `:159` and `:29`. |
| B1 | Builder | Hardware realism of the model | 7 | **6** | Builder's "channels stayed honest" misses two verified shortcuts on B1's own anchors: lamp bearing through robot bodies (no occlusion) and turning in place at 60°/s registering about 0.01 r/s against the 0.3 deafness threshold (`:439`). |
| B2 | Builder | Path to a physical build | 5 | **5** | No bench data, no pairing protocol, v1 diagrams and the DESIGN.md "Fig. 4" mismatch all confirmed. |
| N1 | Naturalist | Mechanistic fidelity | 7 | **7** | Stalk share (7.0%, 9/38) and the `:79` fix confirmed; `:211` and `:201` overstatements remain, as the Naturalist says. |
| N2 | Naturalist | Biology used for function | 7 | **7** | Saturation confound confirmed (57.7% / 53.6% of the arena); pooled light survives my agreement-only control, so the tested-borrowing credit stands. |
| P1 | Postdoc | Verified soundness | 6 | **6** | See above. |
| P2 | Postdoc | Reproducibility and hand-off | 8 | **8** | See above. |

**Roll-up:** 6.17 / 10 (Major revision)

| Reviewer | Recommendation |
| --- | --- |
| Advisor | Major revision |
| Reviewer 2 | Reject |
| Champion | Minor revision |
| Builder | Major revision |
| Naturalist | Minor revision |
| Postdoc | Major revision |

| Venue bar | Met? |
| --- | --- |
| Frontiers in Robotics and AI (perspective) | no: roll-up 6.17 < 6.5; a Reject recommendation |
| ANTS / DARS (full paper) | no: roll-up 6.17 < 7.5; below floor 6: R1, R2, B2; core < 7: A1, R1, R2; a Reject recommendation |

**Cost:** 5 reviewers + postdoc; ~1100 sim runs incl. held-out and dim controls
