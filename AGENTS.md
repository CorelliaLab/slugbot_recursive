# AGENTS.md: building on slugbot v3

You (an AI agent or a human) have been handed a perspective project: an idea, four working simulations, a hardware starting point and a short paper. Nothing here is finished. Your job is to push it somewhere new. This file tells you what exists, how it fits together, what's still open, and the house rules.

This is **perspective v3**, developed in a recursive review loop ([`RECURSION.md`](RECURSION.md)): each iteration revises the repo, six fresh reviewer agents review it, and a 12-criterion score is recorded in [`SCORES.md`](SCORES.md). v1 is [CorelliaLab/slugbot](https://github.com/CorelliaLab/slugbot) and v2 is [CorelliaLab/slugbot_redux](https://github.com/CorelliaLab/slugbot_redux); their reviews are in `reviews/archive/`. `reviews/RESPONSE.md` answers the latest review point by point. Read it before you change anything the review was about.

## The idea in one paragraph

A swarm of small wheeled robots whose only map-building channel is **physical contact** (they also hear click pulses, see a lamp, and read a compass) re-enacts the life cycle of the social amoeba *Dictyostelium discoideum*. Robots feed while food lasts. When it runs out they get hungry, and hungry robots relay click pulses as excitable waves: the first to fire spontaneously becomes a pacemaker, everyone else fires once and goes refractory, and robots stream toward the pulses into a mound, stopping to listen between moves because their microphones are deaf while they drive. Each robot builds a private map of the mound from contact lists gossiped only between touching robots. When its map stops growing, it turns slug, and the slug crawls toward a lamp (the dispersal site) on those maps. There it culminates once a fifth of a robot's map stands in the light: front robots stay behind as a "stalk", the rest scatter as spores, and both lie dormant until food returns. Every robot decision passes through one function, `makeBrain()`, that sees only an observation object, and a test enforces that.

## Repo map

| Path | What | Notes |
| --- | --- | --- |
| `sims/v4-relay-cycle.html` | **The headline sim.** Sensing contract, starvation trigger, relay waves, N-free slug onset, light-seeking slug, stalk and spores | The brain is the block between `BRAIN BEGIN` and `BRAIN END` |
| `sims/v1-touch-slug.html` | Touch rules and the teardrop slug (oracle COM, unicycle) | Source of the appendix tail-lag figure |
| `sims/v2-life-cycle.html` | v1-era life cycle with a central oracle | Kept for comparison |
| `sims/v3-decentralized.html` | v1-era decentralized cycle | Kept for comparison; it reads global state (see `reviews/archive/v1/`) |
| `experiments/harness.mjs` | Runs a sim's own `<script>` headlessly with a seeded RNG | One implementation only |
| `experiments/jobs.mjs` | One function per kind of run (v1 slug, v4 slug, maps, scaling, life cycle) | Returns plain JSON rows |
| `experiments/run_sweeps.mjs` | Builds the job lists, runs them on all cores, writes `results/*.json` | `node experiments/run_sweeps.mjs [slug|slug4|maps|scaling|cycle|robust|mech|dim|all]`; `run_ckpt.mjs` runs life-cycle conditions resumably (a container restart loses only runs in flight); `rerun_conds.mjs` re-runs only some life-cycle conditions |
| `experiments/test_contract.mjs` | The sensing-contract test | CI runs it |
| `experiments/test_determinism.mjs` | Same seed, same row | CI runs it |
| `experiments/plot.py` | Figures, LaTeX tables and every in-text number (`paper/generated/`) | No hand-edited numbers |
| `experiments/record.mjs`, `make_video.py` | Recordings, the video and the section GIFs | |
| `paper/` | LaTeX paper, `refs.bib`, reference checker, `generated/` | CI builds it and fails on LaTeX errors |
| `hardware/` | `DESIGN.md`, `bom.csv`, diagrams | Camera-assisted and decentralized builds |
| `site/` | GitHub Pages project page; `v1-review.html` keeps the v1 review | Deployed by `.github/workflows/pages.yml` |
| `reviews/` | `archive/v1/` and `archive/v2/` (the earlier self-reviews, unedited), `iter_NN/` (this project's per-iteration reviews and scorecards), `RUBRIC.md`, `BRIEF.md` and `RESPONSE.md` | The current revision plan is the Must/Should/Nice list in the latest `reviews/iter_NN/06-postdoc-meta.md` |
| `PERSPECTIVE_TEMPLATE.md`, `SELF_REVIEW_TEMPLATE.md`, `HOW_TO_REVIEW.md` | The format, the review process, and a guide for reviewers | |

## The sensing contract

The brain may read only these fields of `obs` (and its own memory, the parameters `P`, and `Math`):

| Field | Meaning | Imperfections |
| --- | --- | --- |
| `dt` | Elapsed time on the robot's own clock | Rate error `clk` |
| `touch[8]` | Force per body sector, robots and walls | Skin `skin`, noise `tnoise`, threshold `tthr` |
| `contacts` | `{id, k}` per touching robot | Paired once per contact; wrong (nearby) ID with probability `pairerr` |
| `heading` | Compass heading | Per-robot bias at power-up `yb0`; random-walk drift `drift` |
| `inbox` | Gossiped entries `[id, entry, age]`, from robots that sensed touching this one and paired its ID | Loss `loss`, rate `mhz`, lifetime `ttl` |
| `pulse` | Two candidate bearings (front/back ambiguity) of the nearest click within `hear` | Bearing noise `bnoise`; `null` while the robot moves faster than `deaf` |
| `food` | `{here, smell}`: on food, and a bearing to food within `smell` | Bearing noise |
| `light` | `{dir, I}`: lamp bearing and intensity; `null` beyond `lrange`. With `lmode` 1 (dim lamp) `dir` is `null` and `I` is a shallow 8-level gradient | `ln`; intensity saturating, quantized to 8 levels; `lmode` 1: drifting per-robot offset `lsd`/`ltau`, white noise `lw` |
| `oracle` | Only when an oracle is on: `{com, n}`. Modes: `'lp'` touching component with its COM low-pass filtered over `ttl`; `'pos'` exact positions of the robots in the robot's own map; `'posf'` the same refreshed at `maphz`; `'posc'` only map members in the robot's touching component; `true` touching component; `'win'` touching component remembered for `ttl`; `'slug'` v2 slug-robots-only | For comparison |

The brain gets `P` as a frozen whitelist (`BRAIN_P` in the sim) without `n` or any world setting. Robots do not know N, their position, the arena, the food or lamp position, or a global time. Odometry is the brain integrating its own commands with encoder noise `odo`. If you add a sense, add it to `observe()`, to this table, to the table in the sim page and in the paper, and to `ALLOWED_OBS` in `test_contract.mjs`.

## The rules (what every robot does)

Units: **r = one robot radius**. Parameter names match `P` in `sims/v4-relay-cycle.html`.

1. **Feed.** Wander; steer to food within `smell`; eat while on it. Hunger resets while eating and grows otherwise.
2. **Starve and relay.** When hunger passes `hcomp` a robot is competent. Hearing a pulse while not refractory: fire once after `delay`, then ignore pulses for `refr`. A competent robot that has heard nothing for a random `2–6 × pace` fires on its own and becomes a pacemaker (period `pace`); a pacemaker that relays someone else's wave stops being one, and one that nobody reaches for `10 × pace` gives up.
3. **Stream.** After a pulse, move toward it for `chemo` seconds, then hold still and listen until the next pulse (up to `2 × pace`). With nothing to follow, search in `wmove`-second bursts separated by `wlisten` seconds of listening (`listen` = 0 turns the pauses off). With no earlier bearing, turn `resolve` degrees and let the next pulse pick front or back. Touching robots move toward the bearing during `chemo` unless interior.
4. **Interior vs edge, crawling, contact target, front settling, teardrop** (slug stage): the v1 rules, unchanged, with the COM taken from the robot's own map and the head direction from its own light sensor. See Sec. 3 of the paper for the equations.
5. **Gossip maps.** Entries: ID, contact IDs per sector with compass bearing, stage key κ = 5c + s, at-site flag, averaged light level, version. `bcast` 1 switches to one broadcast frame per period with only unsent entries. `gfit` 1 fits a plane to the light levels across the map and steers up it when there is no bearing. `photo` 1 (ablation) sends starving robots straight for the lamp, or run-and-tumble on the light level when there is no bearing. Offered to touching robots at `mhz`; ages tracked on each robot's own clock; ignored after `ttl`. Layout: breadth-first walk plus `sweeps` relaxation sweeps.
6. **Slug onset without N.** In stage 1, touching, map size ≥ `nmin`, and no growth by more than one robot for `settleT` seconds → slug. Slug and later stages spread as rumors; a robot that is mid-slug ignores rumors from a later cycle.
7. **Migrate and culminate.** The slug heads along its light bearing; without one it keeps its last head direction, or a random heading picked at slug onset. A robot whose light intensity is above `siteI` flags itself as at-site. When at least `siteShare` of the robots in its own map are flagged, it holds and fades for `grow` seconds.
8. **Stalk and spores.** Robots in the front `stalk`% of their own map (along their head direction) stay for `stalkT` seconds; the rest drive `spread` r from the COM they remember, by odometry. Then both lie dormant, without getting hungry, until they sense food.

## House rules

- **Sims stay single-file HTML** with no dependencies and no build step. Anyone should be able to double-click one.
- **The brain stays closed.** All v4 robot logic lives in `makeBrain()`. CI runs `test_contract.mjs` on every push; it must pass.
- **The experiment harness runs the sims' own code.** Don't fork the logic into a second implementation; change the sim, then re-run the harness.
- **Every figure, table and in-text number is regenerated by a script.** Numbers in the paper are `\macros` from `paper/generated/numbers.tex`, written by `plot.py`. Never type a result into the `.tex`.
- **Ten seeds** for every reported result, with sample s.d. or 95% CIs. Treat smaller differences as noise.
- **Outcome metrics against ground truth.** A metric must be able to fail. "The run finished" is not an outcome.
- **References:** every `\cite` must resolve in `paper/refs.bib`, and every entry needs a DOI or URL. Run `python3 paper/tools/check_refs.py` before committing paper changes. CI also checks that the links resolve.
- **Honesty about results.** The sims are toy physics. Report what they show and where they break; don't overclaim. Never call the swarm "touch-only": it is touch-first (see the contract).
- **Placeholders** for human-only information are marked `TODO(author)`. Never invent names or affiliations.
- **Credit.** Keep the AI-contribution statement accurate if you change who did what.

## Open questions (good places to start)

These match Sec. 9 of the paper.

1. **A task the collective must win.** On both lamps (bright with bearing, dim without) a lone robot culminates more of the swarm than the slug (Sec. 7 and 7.1 of the paper). Pick a task before running it: a gradient too weak for one robot even over time, a goal one robot cannot reach (pushing, crossing a gap), or a site behind clutter. Add a BEECLUST baseline.
2. **Hearing, pairing and airtime on hardware.** Can a stopped robot hear a click next to running neighbors? What pairing error does radio contact pairing reach on persistent contacts? Can ESP-NOW carry 1 Hz broadcasts of unsent entries (about 11 bytes/s per robot in the sim)?
3. **Bench numbers.** Force-vs-ADC per sector, 1,000-bump drift, and mecanum pushability; set `skin`, `tnoise`, `tthr` and `brake` from them.
4. **Remembered membership or a smoothed center?** On held-out seeds exact positions match own maps; a memoryless contact body with a low-pass-filtered COM (`oraclelp`) works as well as one remembered for `ttl` (`oraclewin`). Design a test that separates them.
5. **Recruitment and fragmentation.** The first culminating body is about a quarter of the swarm, and several pacemakers make several slugs. Can a faster center win reliably, and can a signalling slug tip keep recruiting?
6. **Separate hop count from N** in the scaling law, with bodies that stay elongated (a corridor arena).
7. **Rumor robustness.** Accept stage changes only from robots touched recently, or from a quorum.
8. **Interior crawling, scaling past 100 robots**, and **a C++ port of the brain** with a replay test.

## Suggested first tasks for an agent

- Run `node experiments/test_contract.mjs`, then `node experiments/run_sweeps.mjs slug4` and `python3 experiments/plot.py slug4` and check that `paper/generated/tab_slug4.tex` reproduces.
- Add a `relay` direction cue that uses which touch sector delivered a pulse first (Borrow #1 in `reviews/archive/v1/05-naturalist.md`), and compare streams.
- Write `firmware/brain.{h,cpp}` from `makeBrain()` with a replay test.
- Add obstacles to v4 and see whether the slug flows around them.
