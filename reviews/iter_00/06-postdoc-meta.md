# The Postdoc — Meta-review of "Slugbot v2: A Touch-First Swarm That Starves, Relays and Migrates Like a Slime Mold"
**Reviewer:** The Postdoc (meta-reviewer) · **Recommendation:** Major revision · **Confidence:** 4 / 5

## The short version

The five reviewers agree more than their recommendations (four Major, one Reject) suggest. All five say the engineering is now trustworthy. I confirmed that too: the contract test passes with its negative control, the determinism test passes, and `python3 experiments/plot.py` on a copy regenerates `paper/generated/` byte for byte. All five also say the sentences have run ahead of the data. The problems are no longer hidden reads in the code. They are in the inference: what the metrics can detect, what the comparisons hold fixed, and how strongly the abstract states things.

I checked every load-bearing claim I could in about six minutes of runs plus analysis of the committed JSON. Almost all of them hold. Three findings move headline sentences, and I reproduced each one:

1. **The slug-speed metric is blind to bad maps.** With messages at 0.25 Hz, preformed N = 50 slugs move *faster* (0.308 to 0.343 of wheel speed, 3 seeds) than with the default 5 Hz (0.201 to 0.216).
2. **The maps do cost something.** Paired over the shared seeds, own maps culminate 9.7 points less than the oracle (95% CI −15.3 to −4.1), and McNemar on success gives 7 vs 1 discordant pairs, p = 0.070. With pairing error at 5% in the life cycle, joined share stays near 0.7 but culminated share collapses (2/10 runs succeed). That failure is in the maps, not in recruitment.
3. **The headline life cycle relies on hearing while driving.** When robots that are moving cannot hear, which is what DESIGN.md:114 prescribes, N = 50 succeeds in 0/10 runs instead of 5/10.

None of this is fatal for a perspective. All of it is fatal for "maps steer as well as an oracle" and "not the maps" as written. The repo is in good enough shape that the fixes are mostly a week of honest rewriting plus three focused sweeps.

## Where the reviewers agree

- **The contract and reproducibility are real.** The Advisor, R2 and the Champion each ran `test_contract.mjs`. R2, the Naturalist and the Builder reproduced committed cycle rows exactly. I agree.
- **"Only shared medium is physical contact" is false.** The Advisor (W1) and R2 (W3) both make this point, and the Builder implies it. `slugbot.tex:51` and `:350` and `README.md` all say it, while the relay is a 15 r acoustic broadcast and the gossip is planned for ESP-NOW radio.
- **The oracle arm changes more than one thing.** The Advisor (W2), R2 (W4) and the Champion (W1) found the same confound: a different arrival test and the lost-robot exit switched off.
- **The paired data are unused, and the gap is not "within the noise".** The Advisor, R2 and the Champion each independently computed 7 vs 1 discordant pairs and p ≈ 0.07.
- **The "hop-count law" is really 1/T × √h.** The Advisor, R2 and the Champion each fitted h^0.54 T^−1.09, and the loss term p is never varied.
- **The per-N success trend is read from noise.** The Advisor, R2 and the Champion all flag it.
- **The obvious neighbours are missing from related work.** The Advisor, R2 and the Champion name BEECLUST, pulse-coupled oscillators and cooperative localisation.
- **Lead with v4.** The Advisor, R2 and the Champion all object that Fig. 2 is v1 evidence in the lead position.
- **Pairing error must be tested in the life cycle, not only in preformed slugs.** The Advisor (W7), R2 (W3) and the Builder (W4) all ask for this.
- **The lamp is too easy.** R2 (W2) and the Builder (W3) both point out that it gives a global bearing at any range, plus an intensity that encodes distance.

## Where they disagree, and who's right

1. **Reject (R2) or Major (everyone else)?** As a Frontiers perspective, Major is right: the idea is interesting and most claims can be fixed by saying less. For ANTS/DARS, R2's verdict is fair *today*. The central quantitative claim (Table 2) rests on a metric I confirmed cannot fail in the direction that matters. R2 is not being hostile here. R2 is correct.
2. **Does Table 2 show "maps as good as an oracle"?** The Champion lists it as the paper's strongest result (Strength 1, "case for acceptance"). R2 (W1) says the metric is blind. **R2 is right.** I reran the 0.25 Hz probe and got R2's numbers to the third decimal. The speed is the true COM of all N robots (`jobs.mjs:51-61`), so a fragmenting swarm that chases the lamp scores well. The Champion's broader praise of the contact-gossip map as a primitive is still valid. It just isn't *shown* by Table 2.
3. **Do failures come from "recruitment, not maps"?** The Champion (Strength 4) accepts this because joined share is 64% in both arms. The Advisor (W2) says the maps cost about 10 points of culmination. **The Advisor is right.** I confirmed joined 0.644 vs 0.641 but a paired culminated gap of −9.7 points, CI excluding 0. My pairerr = 5% run adds to this: joined 0.70 on average, culminated about 0.25. Recruitment is the larger loss, but the maps are not innocent.
4. **Is arrival "near-tautological" on own maps?** R2 (W2) says it is, citing `\failNoArrOnlyOwn` = 0. The Advisor (W3) says it is a knife edge. **The Advisor has the better reading.**
   - `\failNoArrOnlyOwn` counts runs that fail *only* on arrival (`plot.py:321`). Three own-map runs culminated without arriving, but they also failed the half-swarm test, so the macro hides them.
   - Fifteen of the 37 own-map front distances lie in [4.6, 5.06] r. Moving the disc radius to 4.5 r drops own-map successes from 22 to 17, while the oracle's stay at 28.
   - So arrival *can* fail. It is marginal by design, not guaranteed.
   - R2's underlying point stands: the bearing is global, and intensity encodes range. Only the word "tautological" is too strong.
5. **Does slug fragmentation lower the speed or raise it?** The Champion reads L/W 3.84 at N = 10 as shape, R2 as fragmentation. R2's reading fits the 0.25 Hz probe, where the share of robots still in a slug fell to 0.82–0.94 while speed rose. I'd call this "probably fragmentation, not measured as such".
6. **Is the borrowed biology functional?** The Champion and Naturalist credit the relay ablation. The Naturalist (N2 = 5) says it is the *only* tested borrowing. Both are right. These are not in conflict: one ablation that bites is a strength, and the missing others are a gap.
7. **Static compass offsets.** The Builder (σ = 15°) and R2 (10–20° bias) both found them tolerable. They agree, and that is a nice robustness result the paper could report.

## Checking the reviewers

| Claim | Reviewer | Verdict | How checked |
| --- | --- | --- | --- |
| Contract test passes with negative control | A, R2, C | Confirmed | Ran `node experiments/test_contract.mjs`: "all contract checks passed". `test_determinism.mjs` also passes 3/3. |
| `plot.py` regenerates `paper/generated/` byte for byte | C | Confirmed | Ran on a copy; `diff -rq` is empty. |
| Abstract/conclusion say "only shared medium is physical contact" | A, R2 | Confirmed | `slugbot.tex:51`, `:350`; README.md:7. |
| Oracle changes the arrival rule and disables the lost exit | A, R2, C | Confirmed | `v4-relay-cycle.html:251` (`obs.oracle.site<P.siteR` vs `esite` within `P.arrive`), `:243` (`&&!obs.oracle`). |
| Paired success 7 oracle-only vs 1 own-only, McNemar p ≈ 0.07 | A, R2, C | Confirmed | Python on `cycle_outcomes.json`: 21 both, 7 vs 1, exact p = 0.0703. |
| Paired culminated gap −9.7 pts (CI −15.1 to −4.3) | A | Confirmed | I get −9.72 (t-CI −15.3 to −4.1); the small CI difference is t vs z. |
| Joined share ≈ 64% in both arms | C, A | Confirmed | 0.644 vs 0.641. |
| Own-map success 17/22/22 at 4.5/5.0/5.5 r; 0.5 Hz 3→18; cut 0.4 gives 25 vs 34 | A | Confirmed | Re-scored committed rows: exactly these numbers. |
| 14 of 37 own-map fronts in 4.6–5.06 r | A | Confirmed (15 with closed bounds) | Same script. |
| Knee ∝ h^0.54 T^−1.09; 1/T-only R² 0.83 vs 0.89; ratios fall with N | A, R2, C | Confirmed | Fitted `tab_scaling.tex`: exponents 0.543 and −1.088; R² 0.83/0.886; ratios 1.28 → 0.68. |
| Loss p never varied in the scaling sweep; 5 seeds | A, R2 | Confirmed | `run_sweeps.mjs` scaling uses `SEEDS.slice(0, 5)` and no loss axis. |
| Per-N trend 70% → 40% from n = 10 cells; 0.5 Hz row 70/20/70/20 | A, R2, C | Confirmed | Successes by N: default 6/7/5/4, slowcomms 7/2/7/2. |
| Slug speed is the true COM of all N robots | R2 | Confirmed | `jobs.mjs:51-61` (`truthCom(sim.U)`). |
| 0.25 Hz messages give a *faster* slug (0.308–0.343) | R2 | Confirmed | Patched a scratch `v4slug` to take `mhz`. Seeds 11/22/33 give 0.323/0.308/0.343 vs default 0.216/0.201/0.211; still-in-slug 0.82–0.94. |
| Other rows of R2's probe table (20% pairerr, drift, 0.25 s TTL; largest body) | R2 | Unverified | Not rerun; consistent with the 0.25 Hz row. |
| Lamp bearing is global; intensity encodes distance | R2, B, A | Confirmed | `v4-relay-cycle.html:361`. |
| Arrival is "near-tautological" for own maps (`\failNoArrOnlyOwn` = 0) | R2 | Refuted as stated | The macro counts arrival-only failures (`plot.py:321`). Three own runs grew without arriving; the threshold re-score shows arrival is marginal. |
| Gossip delivered to geometric neighbours `u.nb`, not gated by `tthr`; pairerr never misroutes | R2 | Confirmed | `:385` delivers to `u.nb`; pairerr only rewrites IDs (`:358`). Note that `u.nb` is physical overlap, so delivery is still contact-limited. |
| Wrong IDs drawn from all of `U` | A, R2 | Confirmed | `:358` `Math.floor(Math.random()*U.length)`. |
| N = 120 cycle succeeds in 1/5 for both arms | R2 | Unverified | Not rerun (compute budget). |
| Outcome runs start starved (`food0: 0`) | R2, N, B | Confirmed | `jobs.mjs` `v4cycle`: `{ food0: 0, n, regrow: 1e9 }`. |
| Food-present cycle gives 4/10 at N = 50 | R2 | Unverified | Not rerun. |
| Hearing ignores robot speed; deaf-while-moving drops N = 50 from 5/10 to 0/10 | B | Confirmed | Added `P.deaf` (no pulse if `u.v>0.05`) in a scratch copy: 0/10 succeed, joined 0.20–0.42, slug onset 69–659 s. The RNG stream shifts, so this is not strictly paired. |
| DESIGN.md:114 says to listen while stopped or slow | B | Confirmed | Read the line. |
| `pairerr` cycle condition coded but never swept | A, B | Confirmed | `jobs.mjs` sets `pairerr = 5`; `run_sweeps.mjs` lists only default/oracle/slowcomms/norelay. |
| Life-cycle pairerr lowers success (B: 5→4→2 at 0/1/5%) | B | Confirmed at 5% | Ran the committed `pairerr` condition, N = 50, 10 seeds: 2/10. Joined 0.72 on average, culminated 0.25. 1% not rerun. |
| Arena 90 r² per robot, aspect 1.6 (N = 50 ≈ 8.5 × 5.3 m at r = 100 mm) | B | Confirmed | `:345`, `:280`; arithmetic. |
| BOM $121.31 core, $42.76 decentralized | B | Confirmed | Summed `bom.csv` by variant. |
| ESP-NOW airtime (~540 kB/s swarm payload) exceeds the channel | B, R2 | Unverified | The arithmetic is right; the PHY rate is from memory, and the per-neighbour vs broadcast accounting needs the authors. |
| Spore and stalk hunger reset on a timer, not on food | N | Confirmed | `:258`, `:264` `setStage(...);m.h=0`. This contradicts RESPONSE.md:101. |
| Relay and pacemaker state cleared at slug onset | N | Confirmed | `:142` (`m.pace=false;m.fireAt=-1`). |
| All pacemakers fire with the same period | N | Confirmed | `:231`; only the initial `pt` is randomised. |
| Fig. 2 comes from the v1 simulator | A, R2, C | Confirmed | `slugbot.tex:145`, `:150` say so. |
| BEECLUST, Mirollo–Strogatz, Roumeliotis, Garnier not cited | A, R2 | Confirmed | Grep of `refs.bib` (27 entries) finds none. Kilobot is cited. |
| "This is version 2…" in the abstract; changelog structure | C | Confirmed | `slugbot.tex:51`, `:400`, Table 3 v1/v2 columns. |

## What to ignore (for now)

- **Commercial routes, museum exhibit, teaching kit, carrier PCB, assembly hours** (Builder). These are good for later but out of scope for a perspective's acceptance.
- **A full 802.11 PHY/collision model** (Builder W2, R2 W3). For now, a swarm-level airtime *budget*, plus setting the default rate near the knee, answers the question. A simulator of contention is a separate paper.
- **30 seeds per N and N ≥ 120 life cycles** (R2 request 5). Drop the N-trend claim instead. Treat scaling past 100 as an open question with one honest probe, not a sweep.
- **Most of the Naturalist's "Borrow these next" list** (frequency competition, density-gated competence, battery-biased fates, interior crawling). They are excellent open questions. The Naturalist's own probe showed the cheap version of the signalling tip does not help, so none of them belongs in this revision. Two exceptions are in the plan: fix the germination claim, and fix Table 3.
- **The IR beacon swap.** Model the lamp honestly first.
- **Slug shape at N = 10** and the 5.5 s minimum migration. These are minor once the metric is fixed.

## The revision plan

### Must

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| M1 | Rewrite the abstract, conclusion and README headline. Use "maps built only from contact" or "touch-first" (never "only shared medium"), "checks the decision function reads only its observation" (not "prove"), drop "tested hop-count law", drop "not the maps" and "version 2 … self-review" | S | A W1, W6; R2 W3, W6; C W4 | `grep -n "only shared medium\|prove\|not the maps\|version 2" paper/slugbot.tex README.md` returns nothing that the data contradict |
| M2 | Map-sensitive slug metrics and a no-map control. Add largest-body share, its own speed and time to break-up to `v4slug`. Add a local-only steering arm (free-arc direction, contact-count size). Report 0.25 Hz and 5% pairerr rows | M | R2 W1; C W3 | A new Table 2 where degraded maps visibly lose on the body metric, and own maps sit measurably above the no-map arm, or the paper says they don't |
| M3 | A one-variable oracle (COM and size only; same arrival and lost rule) and paired analysis. Report McNemar and the paired culminated CI. Add a threshold-sensitivity panel (disc 4.5/5/5.5 r × culminated 0.4/0.5) or make culminated share and front distance the primary endpoint | M | A W2, W3; R2 W4, W5; C W1 | Sec. 7 states the map cost as "X ± Y points" from a paired, single-variable comparison robust to the threshold |
| M4 | Refit the scaling law with free exponents. Add bootstrap CIs on knees, 10 seeds and a loss axis (p ∈ {0, 10, 30, 60}%). Rewrite Sec. 6.4 around f* ∝ h^α/T | M | A W4; R2 W6; C W2 | Fig. 5 has per-knee error bars; α with CI is in the text; the (1−p) factor is tested or removed |
| M5 | Commit the life-cycle runs that hardware will break. Add `pairerr` at 1% and 5%, and a deaf-while-moving sensor model with a stop-to-listen brain rule, to `cycle_outcomes` | M–L | B W1, W4; A W7 | Sec. 7 reports both conditions. The hardware pairing budget is set from life-cycle success. The headline cycle runs with the stop-to-listen rule, or the paper states plainly that it needs hearing on the move |
| M6 | Related work: BEECLUST, pulse-coupled oscillators/firefly sync, cooperative localisation and distributed centroid estimation, Dicty-inspired robot aggregation. Restate the delta against each | S–M | A W10; R2 W8 | Each is cited from a checked source, and "What is new" names the delta per neighbour |
| M7 | Delete "Success falls with swarm size…" or fit a logistic model in N with a CI | S | A W5; R2 W5; C W5 | No per-N claim without a CI |

### Should

| # | Item | Effort | Answers | Done when |
| --- | --- | --- | --- | --- |
| S1 | Lamp realism: finite range, SNR-dependent bearing noise, occlusion by robots. Or a control where only edge robots see the lamp and the heading travels by gossip | M | R2 W2; B W3 | One row in Table 2 and one in Sec. 7 under the harder lamp |
| S2 | Restructure: neutral title, open with the contact-gossip map, move v1 history and Fig. 2 to an appendix (or regenerate Fig. 2 in v4) | M | C W4; A W8 | No "v1/v2" in the title, abstract or Sec. 1; the first results figure is v4 |
| S3 | Biology ablations: refractory = 0; starvation trigger vs a food-beacon trigger with `food0 > 0`. Fix germination (gate on food, or call it a timer). Fix the Table 3 rows (size regulation "no", pacemaker competition "first wins", slug coordination "no") and RESPONSE.md:101 | S–M | N W1, W2, W5–W7 | Table 3 matches the code. At least two more borrowed mechanisms have an ablation row |
| S4 | Swarm-level comms budget: aggregate bytes/s at N = 50 in one radio cell; set the default rate near 1.5× the knee and rerun the default cycle | S | B W2; R2 W3; C W7 | One line in Sec. 6.3 and DESIGN.md:148 replaced with a computed number |
| S5 | Draw wrong IDs from nearby robots; optionally let pairing error misroute a delivery | S | R2 W3; A W7 | Sec. 6.3's "same body" sentence is tested or deleted |
| S6 | State the floor area per N at r = 100 mm in DESIGN.md and the build plan | S | B W5 | The build plan names a room size and tag resolution |

### Nice

- Commit to a predicted knee at N = 200 (from α) before running it (A Q3, C Q3). Effort S–M. Done when the prediction is in the repo history before the result.
- Log the dropped knee combinations in `plot.py` `knee()` (A, red pen). Effort S.
- Add one N = 120 probe (5 seeds per arm) reported as an open question. Effort S.
- Report the static-compass-offset tolerance that the Builder and R2 both found (S).
- Add a one-sector Velostat bench sheet once any hardware exists (B W6). Effort M.

## Reframing the story

**One-sentence claim.** *"Robots that exchange relative-position notes only through physical contact can each keep a map of the body they belong to; we measure what that map costs (a gossip rate that grows as roughly √h/T and a pairing-error budget near 1%) and what it buys a migrating collective against a no-map baseline and a ground-truth oracle, inside a Dictyostelium-ordered life cycle whose excitable relay demonstrably recruits the swarm."*

**Framing that survives Reviewer 2.**
- Present the contact-gossip body map and the enforced sensing contract as the contribution. Present the slime-mold life cycle as the testbed and demonstration, not the claim.
- State the non-contact channels (sound for recruitment, light for the goal, radio for carrying messages) up front as part of the design. Claim only that the *maps* are contact-built.
- Report the map's effect as a paired, single-variable number with a CI on a metric that fails when the maps fail, even if that number is "the map costs 10 points of culmination and buys Z over no map".
- Report the √h scaling as the finding it is. The paper's own parallel-paths story already predicts it.
- Say "the relay is the one borrowed mechanism we have shown does work", and list the rest as hypotheses.

**Distance to each venue.**
- *Frontiers perspective (roll-up ≥ 6.5, floors ≥ 5, no Reject):* today the roll-up is 5.5, with R2 = 4 and P1 = 4 below the floor and one Reject. M1, M3's analysis half, M4's refit, M6 and M7 are mostly writing and committed-data analysis. They should lift A1, R2, C1 and C2 by one or two points each and take P1 out of the critical band. Add M2 and this is within reach in one iteration.
- *ANTS/DARS full paper (≥ 7.5, floors ≥ 6, A1/A2/R1/R2 ≥ 7):* far. It needs all seven Musts, including the new experiments (M2, M3, M5), and at least S1. Even then R1 depends on how the map fares once the lamp is made harder. Realistically that is two iterations.

## Note to the author

You did the hard part. Last round the code was the problem. Now the code is the strongest thing in the repo, and I could check every claim the reviewers made in minutes because of it. What is left is mostly about letting the data speak in their own size. Your body text already hedges well. The abstract and conclusion are the parts promising more than Table 2 and Fig. 6 can deliver.

Two things I'd take personally, in a good way:

1. The 0.25 Hz probe. A slug that goes faster with worse maps is telling you the speed metric measures the lamp, not the map. Build the metric that can fail, and the no-map control, and you will finally know whether the map matters. Whichever way it comes out, that answer is the paper.
2. The deaf-while-moving result. Your own hardware doc says the robots can't hear while driving, and the cycle dies without that ability. That's an afternoon of stop-to-listen logic, and it's exactly the kind of fix that makes a builder trust you.

Don't chase every borrowing the Naturalist listed this round. Keep them in the open questions, where they'll attract people. Fix the germination wording today; it's one line and it's the only place where the response letter says something the code doesn't do.

## Final score vector
| ID | Criterion | Reviewer score | Final score | Reason |
| --- | --- | --- | --- | --- |
| A1 | Claims match evidence | 5 | 5 | Kept: every supporting claim (only-shared-medium wording, paired −9.7 pt culmination gap, h^0.54 fit) confirmed against the repo. |
| A2 | Statistical and experimental rigor | 5 | 5 | Kept: McNemar 7 vs 1, threshold re-score 17/22/22, 5-seed knees without CIs, unswept p all confirmed. |
| R1 | Robustness to hostile probing | 5 | 5 | Kept: the "tautological arrival" sub-claim is overstated (arrival is marginal, not impossible), but the score rests on confirmed points (blind speed metric reproduced at 0.25 Hz, global lamp, two-variable oracle). |
| R2 | Novelty and positioning | 4 | 4 | Kept: BEECLUST, pulse-coupled oscillators and cooperative localisation are confirmed absent from refs.bib; the delta is "the combination". |
| C1 | Significance of the contribution | 6 | 6 | Kept: the contact-gossip map is a citable primitive, but its benefit is not yet shown by a metric that can fail. |
| C2 | Clarity and narrative | 6 | 6 | Kept: changelog structure and the v1 Fig. 2 in the lead position confirmed. |
| B1 | Hardware realism of the model | 5 | 5 | Kept: deaf-while-moving 5/10 → 0/10 reproduced; global lamp and unmodelled airtime confirmed. |
| B2 | Path to a physical build | 6 | 6 | Kept: BOM totals and arena arithmetic confirmed; no bench data, no pairing mechanism. |
| N1 | Mechanistic fidelity | 7 | 7 | Kept: relay cleared at slug onset, timer germination and fixed pacemaker period all confirmed; deviations are mostly named. |
| N2 | Biology used for function | 5 | 5 | Kept: only the relay is ablated; outcome runs start starved (`food0: 0`) confirmed. |
| P1 | Verified soundness | 4 | 4 | No code bug, but three confirmed contradictions move headline sentences: the speed metric rises with worse maps, the paired map cost of −9.7 pts contradicts "not the maps", and the cycle fails 0/10 without hearing on the move. |
| P2 | Reproducibility and hand-off | 8 | 8 | Contract and determinism tests pass, plot.py regenerates every number byte for byte, AGENTS.md is complete; minor: the knee() drop is silent, and the pairerr condition is coded but never committed. |
