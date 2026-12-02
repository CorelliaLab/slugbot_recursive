# How to review this repo

*Suggestions for agents (and humans) reviewing slugbot v3. Use whatever helps and skip the rest. Nothing here is a rule. The house rules live in [`AGENTS.md`](AGENTS.md).*

Slugbot is a **perspective**, not a results paper. A useful review asks two questions:

1. Does every claim match the evidence in the repo?
2. Could someone pick this up and keep going?

It doesn't ask whether the work is novel or complete. Those were never the goals.

**This is v3, iteration 01 of a recursive review loop.** Earlier reviews are in `reviews/iter_*/` and `reviews/archive/`. `reviews/RESPONSE.md` says what was done about each point of the latest review. A good review checks whether those answers hold up, as well as looking for new problems.

---

## 1. Orient in ten minutes

Read in this order:

1. `README.md`: what's here and who did what.
2. `AGENTS.md`: the idea, the sensing contract, the rules, the house rules and the open questions.
3. The paper, `paper/slugbot-perspective.pdf` (source: `paper/slugbot.tex`; every number in it is a macro from `paper/generated/numbers.tex`). Skim the figures first.
4. `reviews/RESPONSE.md`: what changed since v1 and why.
5. Open `sims/v4-relay-cycle.html` in a browser and watch one full cycle (about 4–6 minutes of sim time at default speed). Tap a robot to see its private map; toggle the oracle.

You should now be able to say in one sentence what each of `sims/`, `experiments/`, `paper/`, `hardware/`, `site/` and `reviews/` is for. If you can't, that's a finding about the docs.

---

## 2. Pick a review track

### A. Claims vs. evidence (highest value)

Every number in the paper is a `\macro` defined in `paper/generated/numbers.tex`, which `experiments/plot.py` writes from `experiments/results/*.json`. Tables 2 and 4 are `\input` from `paper/generated/`.

| Claim in paper | Where it comes from |
| --- | --- |
| Slug speed and length/width vs. tail lag (appendix figure) | `run_sweeps.mjs slug` → `results/slug_vs_lag.json` → `plot.py fig_slug` (v1 sim) |
| Preformed slug: own maps vs. exact-position oracle vs. degraded maps, largest-body share (Table 2, Sec. 6.1) | `run_sweeps.mjs slug4` → `results/slug_maps_vs_oracle.json` → `plot.py tab_slug4` |
| Map completeness, spurious share, COM error vs. loss / rate / drift / pairing error; bytes per second (Fig. 4, Sec. 6.3) | `run_sweeps.mjs maps` → `results/maps_vs_comms.json` → `plot.py fig_maps` |
| Hop eccentricity, knees, free-exponent fit and held-out points (Fig. 5, Table 3, Sec. 6.3, abstract) | `run_sweeps.mjs scaling` → `results/scaling.json` → `plot.py fig_scaling` (also writes `generated/tab_scaling.tex`) |
| Life-cycle success, culminated share, paired tests, threshold sweep (Fig. 6, Tables 5–6, Sec. 7, abstract) | `run_sweeps.mjs cycle` → `results/cycle_outcomes.json` → `plot.py fig_cycle` |
| Life cycle under pairing error, loss, hearing, light range (Table 7, Sec. 7.1) | `run_sweeps.mjs robust` → `results/cycle_robust.json` → `plot.py tab_robust` |
| Teaser, relay-wave snapshot, map snapshot | `experiments/record.mjs` → `results/rec_*.json` (gitignored; regenerate) → `plot.py` |
| "Isolated brain reproduces the run" (Sec. 3) | `node experiments/test_contract.mjs` |
| \$121 / \$164 per robot | `hardware/bom.csv` (core; core + decentralized) |
| Battery life 1.4 h / ~50 min | `hardware/DESIGN.md` power table (estimates, unmeasured) |

**How:** for each number in the text, find the JSON field it came from and compare. Check the definitions in `experiments/jobs.mjs`: what "success", "complete", "spurious" and "knee" actually compute, and whether they could fail.

**Problems look like:** a number with no source, a figure that doesn't regenerate, a metric that cannot fail, or wording like "shows" where the evidence only "suggests".

### B. Reproduce

```bash
node experiments/test_contract.mjs            # sensing contract (about 1 min)
node experiments/test_determinism.mjs         # same seed, same row
node experiments/run_sweeps.mjs slug4         # or slug | maps | scaling | cycle | all  (--jobs N)
node experiments/record.mjs 22                # recordings for teaser / snapshots / video
python3 experiments/plot.py                   # rewrites paper/figures/*.png and paper/generated/*.tex
python3 experiments/make_video.py             # media/slugbot.mp4 and media/gifs/*.gif (needs ffmpeg)
python3 paper/tools/check_refs.py             # add --online if you have network
cd paper && pdflatex slugbot && bibtex slugbot && pdflatex slugbot && pdflatex slugbot
```

- Runs are seeded (xorshift replaces `Math.random` in the harness) and rows are saved in job order, so the same command should give byte-identical JSON however many workers ran it. If it doesn't, that's a bug.
- `all` takes about 40 minutes on four cores; `scaling` and `cycle` are the slow ones.

### C. Paper ↔ code consistency

| Paper | Code (`sims/v4-relay-cycle.html` unless noted) |
| --- | --- |
| Sensing contract, Table 1 | `observe()` (what is built) and `makeBrain()` (what is read); `ALLOWED_OBS` in `test_contract.mjs` |
| Contact target, Eq. 1 | `need()` and the `dn`, `fw`, `dnb` lines in the slug stage of `step()` inside `makeBrain()` |
| Crawl law, Eq. 2 | `slugUnit()` inside `makeBrain()` |
| Relay, pacemakers, streams (Sec. 5) | stage 1 of `step()` inside `makeBrain()` |
| Slug onset without N | the `nmin`/`settleT` test at the end of stage 1; `enT` in `computeMap()` |
| Entries, gossip, layout (Sec. 6.1, Eq. 3–4) | the "own entry", "gossip" and "map" blocks of `step()`; `computeMap()` |
| Hop-count law (Eq. 5) | `v4scaling()` and `eccentricity()` in `experiments/jobs.mjs`; `knee()` in `plot.py` |
| Culmination, stalk and spores | stages 3–4 of `step()`; `setStage(…, 4)` for the role |
| Oracle | the `memC` block in the world `step()` and `obs.oracle` in `observe()` |
| Parameter table (Appendix A) | `P={...}` |

**Problems look like:** a constant in the paper that differs from `P`, or a rule described in the paper that the code doesn't implement (or the reverse).

### D. Simulation behavior

- **Does it break?** Push sliders to extremes: N = 10 and 120, loss 80%, rate 0.25 Hz, pairing error 50%, refractory 0.5 s, pulse range 2 r. Note crashes, frozen stages and runaway cycles.
- **Does it cheat?** The contract test is the main check. Also read `observe()`: does any field leak more than Table 1 says (for example, the light bearing is available everywhere, which a real lamp may not allow)? Does the world feed anything back into a robot except through `observe()` and the physics?
- **Mobile:** the sims are meant to run on a phone, so check layout and frame rate at about 390 px wide.

### E. Hardware

- Add up `bom.csv` per variant and compare with `DESIGN.md` and the paper.
- Check the pin table in `DESIGN.md` for conflicts (strapping pins, the DevKitC-1 RGB LED on 38 or 48, I²S and ADC sharing).
- Check the power budget and the Velostat strip geometry.
- Flag anything that would stop a first build.

### F. References

- `check_refs.py` covers keys, fields and DOI/URL format; `--online` checks that links resolve. CI runs both.
- Spot-check that each citation supports its sentence, especially the new related work in Sec. 2 and the novelty statement.

### G. Honesty and credit

- The AI-collaboration statement should agree across the paper, `README.md`, `CITATION.cff`, `site/index.html` and the video's end card.
- Inspirations (the Ze Frank video, Burns et al.) should be marked as inspirations.
- "Touch-only" should appear nowhere as a claim about v2.

### H. Hand-off quality

Pretend you are a fresh agent told *"read AGENTS.md and pick an open question."* Could you start without asking anyone anything?

---

## 3. Known soft spots (good places to dig)

- **Recruitment and fragmentation.** About a third of the swarm never joins a slug, and several pacemakers can win separate patches and make several slugs. Most failed runs reach the lamp with fewer than half the swarm (Sec. 7).
- **The exact-position oracle does not beat the maps.** That is a result, not a bug we know of, but it is surprising. Check `opt.oracle==='pos'` in the sim and the paired numbers in Sec. 7.
- **Success is our definition.** "Front inside the lit disc and at least half the swarm culminated" is a choice; look at the raw distances and fractions too.
- **The scaling law's constant is fitted.** The form is tested (R² ≈ 0.9 over nine points, five seeds); the constant (≈ 0.8) is fitted, not derived, and the law misses in both directions at the extremes. The knee interpolation is log-linear between sweep points.
- **Toy physics.** Contact forces, pushability, Velostat noise and sound propagation are guessed. The light sensor gives a bearing anywhere in the arena.
- **The stalk is a gesture** and the slug shape is reversed relative to the organism.
- **At N = 10 both arms lose a sixth of a preformed slug** (Table 2).
- **Five seeds** for the scaling sweep (ten everywhere else).
- **The hardware diagrams are from v1** (the pin table in `DESIGN.md` is current).

---

## 4. Reporting findings

One finding per item:

```
[severity] short title
Where:     file:line or paper section / figure
Claim:     what the repo says
Evidence:  what you ran or read, and what you got
Suggest:   the smallest change that fixes it (optional)
```

Severity: **blocker** (wrong result, contradicted claim, failed reproduction), **major** (unsupported claim, missing limitation, credit mismatch), **minor** (unclear doc, cosmetic), **idea**.

Open an issue or a PR on `CorelliaLab/slugbot_redux`.

---

## 5. Please don't

- Fill in or change `TODO(author)` fields, names, affiliations or the credit statement.
- Hand-edit figures, JSON results or `paper/generated/`. Change the script and regenerate.
- Fork the sim logic into a second implementation for testing.
- Inflate claims while "improving" the writing.
