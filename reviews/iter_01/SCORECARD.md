# Scorecard: iteration 01

First revision: paired controls, touch-only arm, exact-position oracle, deaf-while-driving hearing, refit scaling law

| ID | Owner | Criterion | Reviewer | Final | Postdoc's reason |
| --- | --- | --- | --- | --- | --- |
| A1 | Advisor | Claims match evidence | 6 | **6** | Confirmed: site contradictions, untested memory claim in abstract, "held-out body shapes", h-definition shift. |
| A2 | Advisor | Statistical and experimental rigor | 7 | **7** | Paired tests and failing controls verified; knife edge, freshness confound and 5-seed knees confirmed as stated. |
| R1 | Reviewer 2 | Robustness to hostile probing | 4 | **4** | Phototaxis (+26.8 pts) and 1 Hz (8→5/10) probes both reproduced; the stale-macro and compass overstatements are not enough to lift it. |
| R2 | Reviewer 2 | Novelty and positioning | 5 | **5** | Five neighbours added (refs.bib:278-323); taxis, swarm-bot phototaxis, consensus centroid and Dicty-robotics still missing. |
| C1 | Champion | Significance of the contribution | 7 | **6** | The verified phototaxis arm beats the showcase life cycle on its own endpoint, and the first body is a median 26% of N; the claim "steer a swarm" is not yet strong and true. |
| C2 | Champion | Clarity and narrative | 7 | **7** | Structure complaints confirmed; prose and generated tables are clear. |
| B1 | Builder | Hardware realism of the model | 6 | **6** | Stress runs reproduced; 5 Hz unicast default and own-motor-only deafness confirmed. |
| B2 | Builder | Path to a physical build | 5 | **5** | DESIGN.md:150/152/169 contradictions confirmed; no bench data. |
| N1 | Naturalist | Mechanistic fidelity | 7 | **7** | Food-gated germination and stage-4 fate assignment confirmed in code. |
| N2 | Naturalist | Biology used for function | 5 | **5** | The refractory probe reproduces (−20 to −25 pts) but lives only in scratch; the repo still ablates only the relay. |
| P1 | Postdoc | Verified soundness | 6 | **6** | See Rubric scores. |
| P2 | Postdoc | Reproducibility and hand-off | 7 | **7** | See Rubric scores. |

**Roll-up:** 5.92 / 10 (Major revision)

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
| Frontiers in Robotics and AI (perspective) | no: roll-up 5.92 < 6.5; below floor 5: R1; a Reject recommendation |
| ANTS / DARS (full paper) | no: roll-up 5.92 < 7.5; below floor 6: R1, R2, B2, N2; core < 7: A1, R1, R2; a Reject recommendation |

**Cost:** 5 reviewers + postdoc, ~0.8M subagent tokens, ~1.5 h wall; sweeps ~3 h on 4 cores
