# slugbot (recursive)

> **This repository runs a recursive review loop on the slugbot perspective.** It starts from v2 (imported unchanged from [`slugbot_redux`](https://github.com/CorelliaLab/slugbot_redux)) and revises it one iteration at a time against a 12-criterion score from six reviewer personas, aiming at ANTS / DARS and Frontiers in Robotics and AI. How the loop works: [`RECURSION.md`](RECURSION.md). Scores per iteration: [`SCORES.md`](SCORES.md). Every iteration's reviews: `reviews/iter_NN/`. Earlier projects' reviews: `reviews/archive/`.

**A touch-first robot swarm that starves, relays and migrates like a slime mold.**

Small wheeled robots whose only map-building channel is physical contact (they also hear clicks, see a lamp and use a compass). While food lasts they feed. When it runs out they get hungry and relay click pulses as waves, and they stream toward the first pacemaker into a mound. Each robot builds a private map of the mound from contact lists passed only between touching neighbors. When its map stops growing it turns slug, and the slug crawls toward a lamp on those maps. There front robots stay behind as a "stalk" and the rest scatter as spores. That's the life cycle of the social amoeba *Dictyostelium discoideum*, in the right order this time, rebuilt as local rules.

This repository is **perspective v3**: an idea, four runnable simulations, the sweeps behind every number, a buildable hardware starting point, and a short paper. It was rebuilt from the self-review of [perspective v1](https://github.com/CorelliaLab/slugbot) (five reviewer agents and a meta-reviewer, kept unedited in `reviews/archive/v1/`); [`reviews/RESPONSE.md`](reviews/RESPONSE.md) answers them point by point. It's laid out so you can hand the whole thing to an AI coding agent and keep building. Start with [`AGENTS.md`](AGENTS.md).

- **Project site:** https://corellialab.github.io/slugbot_recursive/
- **Paper:** `paper/slugbot-perspective.pdf` (LaTeX source in `paper/`)

## What changed in iteration 03

Iteration 03 answers the review of iteration 02 (`reviews/iter_02/`); see [`reviews/RESPONSE.md`](reviews/RESPONSE.md) and the pre-registration [`experiments/PREREG_iter03.md`](experiments/PREREG_iter03.md).

- **Held-out seeds** (121–220, declared before running): own maps still beat touch-only steering by 33 points, and the exact-position oracle now matches own maps, so the earlier 5-point gap was a seed artifact.
- **Mechanism, corrected:** a memoryless contact body with a low-pass-filtered center works as well as a remembered one. The maps supply a center that does not jump when contacts flicker; we can't yet say whether memory or smoothing is the active part.
- **Dim lamp, controls that can fail:** pooling light readings across the map beats each robot following its own gradient (52% vs 29%) and shuffled readings (12%). A lone robot still wins (79%) at every gradient steepness tried.
- **Buildable radio at every size** costs 4–9 points and is equivalent within 10 points only at N = 50. **Everything at once** costs about 20 points; maps keep their lead over touch alone.
- A table of every pre-registered prediction and its verdict, t-based CIs, realized stalk share (7%), a richer feeding test, and three more checked references.

## What changed in iteration 02

Iteration 02 answers the review of iteration 01 (`reviews/iter_01/`); point-by-point answers are in [`reviews/RESPONSE.md`](reviews/RESPONSE.md), and the hypotheses were written down before the runs in [`experiments/PREREG_iter02.md`](experiments/PREREG_iter02.md). All numbers below are generated (`paper/generated/numbers.tex`).

- **An honest baseline.** A lone robot heading straight for the lamp culminates 89% of the swarm, against 59% for slugs on their own maps. On a dim lamp with no bearing, slugs that fit the light gradient across their maps culminate twice as often as slugs that do not (52% vs 25%), but a lone run-and-tumble robot still does better (81%). Neither benchmark needs the collective yet.
- **What the map supplies.** Membership that outlasts contact: an exact-position oracle cut down to robots currently in contact collapses (2 of 40 runs succeed), while the true contact body remembered for a few seconds recovers most of the gap. Fresher geometry does not explain the oracle results.
- **A buildable radio.** A broadcast mode (one frame per second with only unsent entries) runs the cycle on about 11 bytes/s per robot, equivalent to the 5 Hz default within 10 points at N = 50.
- **Biology that bites.** No refractory period costs 24 points of culminated share; starting with food changes nothing.
- **Equivalence margins** for every "tolerated" claim, culminated share as the primary endpoint, compass, neighbour-deafness and lamp stress rows, and scaling exponents with bootstrap intervals.

The v3 iteration 01 changes (touch-only control, paired statistics, deaf-while-driving hearing, refitted scaling law) are summarized in `reviews/iter_01/RESPONSE.md`.

## What's here

| Path | What it is |
| --- | --- |
| `sims/v4-relay-cycle.html` | **The headline sim**: sensing contract, starvation, relay waves, slug to the light, stalk and spores. Open in any browser. |
| `sims/v1-touch-slug.html` | Touch rules and the teardrop slug (true COM). |
| `sims/v2-life-cycle.html`, `sims/v3-decentralized.html` | The v1-era life cycles, kept for comparison. |
| `hardware/` | MVP system design: architecture, mecanum drive, touch skin, power, wiring, parts list (corrected in v2). |
| `experiments/` | Headless harness, tests, parameter sweeps, plotting, video. Every figure, table and in-text number is regenerated here. |
| `paper/` | The perspective paper, bibliography, reference checker, generated tables and numbers. |
| `site/` | The GitHub Pages project site, plus the v1 review page. |
| `reviews/` | `iter_NN/` (each iteration's six reviews, combined `SELF_REVIEW.md` and `SCORECARD.md`), `archive/v1/` and `archive/v2/` (earlier reviews, unedited), `RUBRIC.md`, `BRIEF.md`, `scores.json` and `RESPONSE.md` (answers to the latest review). The review page is `site/review.html`. |
| `AGENTS.md` | Brief for AI agents (and humans): the contract, the rules, conventions, open questions and first tasks. |
| `HOW_TO_REVIEW.md` | Optional guide for reviewing the repo, for agents or humans. |
| `PERSPECTIVE_TEMPLATE.md`, `SELF_REVIEW_TEMPLATE.md` | The Open Perspective format, and how to self-review one. |

## Run it

No build step for the sims: open any file in `sims/` in a browser. To reproduce the numbers:

```bash
node experiments/test_contract.mjs
node experiments/run_sweeps.mjs all      # about 2 h on 4 cores
node experiments/record.mjs 22
pip install matplotlib && python3 experiments/plot.py
```

## Credits

- Idea, direction and review: **Von Simmons**. The idea began as an undergraduate research project.
- Implementation (simulations, tests, hardware docs, experiments, paper drafting, site, video): **Claude Opus 5.5 (Anthropic)**, medium reasoning effort, working as an AI collaborator. The v1 reviews were written by fresh instances of the same model.

## License

Code: MIT (`LICENSE`). Paper, docs, figures and media: CC BY 4.0 (`LICENSE-DOCS.md`).
