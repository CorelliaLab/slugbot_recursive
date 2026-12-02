# slugbot (recursive)

> **This repository runs a recursive review loop on the slugbot perspective.** It starts from v2 (imported unchanged from [`slugbot_redux`](https://github.com/CorelliaLab/slugbot_redux)) and revises it one iteration at a time against a 12-criterion score from six reviewer personas, aiming at ANTS / DARS and Frontiers in Robotics and AI. How the loop works: [`RECURSION.md`](RECURSION.md). Scores per iteration: [`SCORES.md`](SCORES.md). Every iteration's reviews: `reviews/iter_NN/`. Earlier projects' reviews: `reviews/archive/`.

**A touch-first robot swarm that starves, relays and migrates like a slime mold.**

Small wheeled robots whose only map-building channel is physical contact (they also hear clicks, see a lamp and use a compass). While food lasts they feed. When it runs out they get hungry and relay click pulses as waves, and they stream toward the first pacemaker into a mound. Each robot builds a private map of the mound from contact lists passed only between touching neighbors. When its map stops growing it turns slug, and the slug crawls toward a lamp on those maps. There front robots stay behind as a "stalk" and the rest scatter as spores. That's the life cycle of the social amoeba *Dictyostelium discoideum*, in the right order this time, rebuilt as local rules.

This repository is **perspective v3**: an idea, four runnable simulations, the sweeps behind every number, a buildable hardware starting point, and a short paper. It was rebuilt from the self-review of [perspective v1](https://github.com/CorelliaLab/slugbot) (five reviewer agents and a meta-reviewer, kept unedited in `reviews/archive/v1/`); [`reviews/RESPONSE.md`](reviews/RESPONSE.md) answers them point by point. It's laid out so you can hand the whole thing to an AI coding agent and keep building. Start with [`AGENTS.md`](AGENTS.md).

- **Project site:** https://corellialab.github.io/slugbot_redux/
- **Paper:** `paper/slugbot-perspective.pdf` (LaTeX source in `paper/`)

## What changed in v3 (iteration 01)

Iteration 01 answers the baseline review of v2 (`reviews/iter_00/`); point-by-point answers are in [`reviews/RESPONSE.md`](reviews/RESPONSE.md).

- **The maps are shown to matter.** A touch-only arm (no map) succeeds in 1 of 40 life cycles, against 29 of 40 on maps. An oracle with exact positions for the same robots does no better (21 of 40). Oracles that change *which* robots count as the body do worse.
- **Paired statistics** on every comparison, a threshold sweep for the success definition, and a slug metric measured on the largest body (degraded maps now visibly fail it).
- **Hardware-honest channels.** Microphones are deaf while driving and robots pause to listen; the lamp has a 6 m range and quantized intensity; pairing errors persist per contact and name nearby robots; messages go only to sensed contacts by the paired ID; robots boot with a compass bias; the brain gets a frozen parameter list with no N.
- **Bug fixes.** A lapsed robot can no longer drag a migrating slug into the next cycle by rumor; the no-light fallback no longer points at the lamp.
- **The scaling law, refitted:** the knee goes as T^-1.09 and h^0.54, with the 1/(1-p) loss factor confirmed on held-out points.
- **Biology:** dormant spores and stalk until food returns; culmination when a fifth of the map is in the light; corrected comparison table.
- **Related work:** BEECLUST, pulse-coupled oscillators, cockroach aggregation, cooperative localization.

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
