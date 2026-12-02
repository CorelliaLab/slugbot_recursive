# Scoring rubric: the 12-criterion score vector

*This is the objective function for the recursive loop described in [`../RECURSION.md`](../RECURSION.md). The scores for each iteration are in [`../SCORES.md`](../SCORES.md).*

The six reviewer personas (from [`SELF_REVIEW_TEMPLATE.md`](../SELF_REVIEW_TEMPLATE.md)) each care about different things. They were chosen so that no single point of view can pull the project too far one way. A fix that pleases the Champion but hides a shortcut from Reviewer 2 should not raise the score. So the score is not one number. It is a **column vector of 12 criteria, two from each persona**. Each criterion is the thing that persona checked most often and weighted most heavily in the v1 and v2 reviews (`archive/v1/`, `archive/v2/`).

## The criteria

| ID | Owner | Criterion | What a 10 looks like |
| --- | --- | --- | --- |
| **A1** | Advisor | Claims match evidence | Every sentence in the abstract, introduction and conclusion is supported, at the strength it is stated, by data that regenerates from the repo. Hedges sit exactly where the data are thin. |
| **A2** | Advisor | Statistical and experimental rigor | Enough seeds, paired designs where arms share seeds, effect sizes with CIs, single-variable ablations, and controls that can fail. No per-N trend read from noise. |
| **R1** | Reviewer 2 | Robustness to hostile probing | No hidden global information or shortcuts. The sensing contract holds at the level of channels, not just code paths. Headline results survive realistic or extreme parameters. Paper and code agree. |
| **R2** | Reviewer 2 | Novelty and positioning | Related work covers the obvious neighbours (BEECLUST, pulse-coupled oscillators, Kilobot-style self-assembly, cooperative localization, prior *Dictyostelium*-inspired robotics). The delta is stated and defensible. |
| **C1** | Champion | Significance of the contribution | A clear, interesting, transferable contribution that a swarm-robotics audience (ANTS, DARS) would cite. The one-sentence claim is strong *and* true. |
| **C2** | Champion | Clarity and narrative | The paper is easy to follow, leads with its strongest results, and its figures and tables carry the claims. |
| **B1** | Builder | Hardware realism of the model | Every simulated sense and channel behaves as the BOM hardware would: hearing while driving, radio airtime, compass alignment, light-sensor range, contact pairing. |
| **B2** | Builder | Path to a physical build | BOM, design doc, bench tests and a first-build plan are credible on cost, power, comms and assembly. A small team could start building. |
| **N1** | Naturalist | Mechanistic fidelity | Stages, triggers and signalling happen in the organism's order and for the organism's reasons, with deviations named. |
| **N2** | Naturalist | Biology used for function | Borrowed mechanisms measurably improve outcomes, and are tested rather than decorative. |
| **P1** | Postdoc | Verified soundness | After checking reviewers' claimed bugs and mismatches against the repo: no confirmed bug or contradiction that moves a headline number. |
| **P2** | Postdoc | Reproducibility and hand-off | Tests pass, every number regenerates from a script, and `AGENTS.md` lets a successor continue without asking. |

## The scale (same anchors for every criterion)

| Score | Meaning |
| --- | --- |
| 0–2 | Missing, or wrong in a way that invalidates the work. |
| 3–4 | Present, but with a critical flaw. A reviewer would recommend rejection on this point alone. |
| 5–6 | Acceptable with major problems. On its own, this would earn a major revision. |
| 7–8 | Solid, with minor problems. A good venue would accept after a minor revision. |
| 9–10 | Exemplary. It would pass a top venue as it stands. |

Whole numbers only. Score the repository as it is, not its potential.

## Who scores what

1. Reviewers 1–5 score **their own two criteria**, with a one-line reason each, in a `## Rubric scores` table at the end of their review.
2. The Postdoc scores **P1 and P2** and then **audits** the other ten. It may move a reviewer's score by at most ±1, and only with a stated reason: the score rests on a claim the Postdoc refuted, or on a misreading of the repo. Its `## Final score vector` table is the vector of record.
3. `tools/score.py` reads the six reviews in `reviews/iter_NN/`, writes `reviews/iter_NN/SCORECARD.md`, and updates `reviews/scores.json` and `SCORES.md`.

Table format (the parser needs it exactly):

```markdown
## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| A1 | Claims match evidence | 6 | One line. |
```

The Postdoc's table is headed `## Final score vector` and has the columns `| ID | Criterion | Reviewer score | Final score | Reason |`, with all 12 rows.

## Roll-up and venue bars

The **roll-up** is the unweighted mean of the 12 entries, on a 10-point scale. Equal weights are deliberate: weighting toward any one persona is how a loop like this overfits.

The roll-up alone can hide a weak criterion, so each venue bar also has floors.

| Venue | Article type assumed | Roll-up | Every criterion | Also required |
| --- | --- | --- | --- | --- |
| **Frontiers in Robotics and AI** | Perspective | ≥ 6.5 | ≥ 5 | No reviewer recommends Reject |
| **ANTS** (Int. Conf. on Swarm Intelligence) / **DARS** (Distributed Autonomous Robotic Systems) | Full paper | ≥ 7.5 | ≥ 6 | A1, A2, R1, R2 each ≥ 7; no reviewer recommends Reject |

**Why these bars.** A Frontiers perspective is judged mostly on whether the idea is interesting and the claims are honest, so a "solid but with major issues somewhere" profile (around 6.5) with no criterion in the critical band is enough. ANTS and DARS are selective full-paper venues for swarm and distributed robotics. There, rigor and novelty (A1, A2, R1, R2) are what reviewers reject on, so those four must be in the "minor revision" band and the profile as a whole must be clearly above it. These are estimates of what the personas' recommendations imply, not published acceptance thresholds. Neither venue publishes a numeric bar.

The roll-up is also mapped to the familiar recommendation scale for reading convenience: below 5 is Reject, 5 to 6.4 Major revision, 6.5 to 7.9 Minor revision, and 8 or more Accept.
