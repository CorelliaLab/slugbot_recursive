# RECURSION: how this repo improves itself

*A method note for future projects. It explains the loop this repository runs on itself, what it is optimizing, when it stops, and which actions are cheap or expensive in tokens, effort and wall-clock time.*

## The goal

Take the slugbot perspective (v2, from [`CorelliaLab/slugbot_redux`](https://github.com/CorelliaLab/slugbot_redux)) and push it, one revision at a time, toward the bar for two target venues the v1 Postdoc suggested:

- **ANTS / DARS** (swarm-intelligence and distributed-robotics conferences, full paper), and
- **Frontiers in Robotics and AI** (perspective article).

The target is the *content*: claims, evidence, code, hardware and positioning. Formatting to a venue's template and camera-ready work are out of scope and left for a later project.

## The idea: gradient descent on a paper

Treat the repository as the parameters and the review panel as the loss function.

```
          ┌────────────────────────────────────────────────────────────┐
          ▼                                                            │
  read last review ──► revise the repo ──► freeze snapshot ──► 6-persona review ──► score vector ──► stop? ──no──┘
   (Must list)        (update docs,        (commit hash)       (fresh agents,      (tools/score.py,    │
                       re-run only what                         read-only)          SCORES.md)        yes
                       changed)                                                                        ▼
                                                                                              final report
```

1. **Read** the previous iteration's meta-review (`reviews/iter_NN/06-postdoc-meta.md`). Its Must/Should/Nice plan is the "gradient": it says which direction lowers the loss most for the effort.
2. **Revise** the repository. Update existing files in place; never rebuild a document that already exists. Write `reviews/RESPONSE.md` (overwritten each iteration; the previous one is archived inside that iteration's folder) answering each Must item: Done, Partly, or Declined with a reason.
3. **Freeze** a snapshot at a commit and record the hash.
4. **Review** with the six personas of [`SELF_REVIEW_TEMPLATE.md`](SELF_REVIEW_TEMPLATE.md), each a fresh agent with no memory of the revision. The shared brief is [`reviews/BRIEF.md`](reviews/BRIEF.md). This panel *is* the self-review for the iteration.
5. **Score.** Each persona scores its two criteria from [`reviews/RUBRIC.md`](reviews/RUBRIC.md); the Postdoc audits and writes the final 12-entry vector. `python3 tools/score.py NN "note"` writes the scorecard and updates [`SCORES.md`](SCORES.md).
6. **Archive and commit.** All six reviews, the scorecard and the response stay in `reviews/iter_NN/` for good. One commit per iteration, straight to `main`.

### Why a vector and six personas

A single score invites overfitting: the cheapest way to raise an average is to please the friendliest reviewer. The six personas pull in different directions (rigor, hostility, advocacy, buildability, biological fidelity, verification), so the loop only improves the roll-up by improving something every persona can see. Equal weights keep it that way. The venue bars add per-criterion floors so a high average cannot hide a weak criterion.

### Guarding against fooling ourselves

- **Fresh reviewers every round.** Reviewers are new agents and never see the revision conversation.
- **No peeking at old scores.** The reviewers' snapshot has `SCORES.md`, `reviews/scores.json`, the scorecards and the rubric tables of earlier reviews removed, so they cannot anchor on the last number. They do see earlier reviews' text and `RESPONSE.md`, as a human reviewer of a resubmission would.
- **Same model caveat.** The reviewers are the same model that revises. Fresh starts remove memory, not shared blind spots. Treat the vector as a rehearsal signal, not a measurement of real acceptance odds.
- **Reviewer noise.** Scores are whole numbers from different agents each round, so the roll-up moves by roughly ±0.3 from noise alone. Don't read a single-criterion change of 1 as a real effect unless the review gives a concrete reason.
- **Keep the best, not the last.** If an iteration regresses, the next one starts from the regression's review, but the final report names the best iteration and its commit.

## Stop rules

The loop stops at the first of these:

| Rule | Value | Why |
| --- | --- | --- |
| Iteration cap | 8 revision rounds after the baseline (iterations 01–08) | Caps total cost at roughly 9 review panels. |
| Plateau | Two consecutive iterations each improve the roll-up by **< 0.25** | 0.25 is just under the reviewer noise floor, so two rounds below it means the loop is chasing noise. |
| Target met | Both venue bars met | Nothing left to optimize for these venues. |
| Blocked | The Must list needs something the loop cannot do (real hardware, a human-only fact) | Stop and ask instead of polishing around it. |

## What is safe, and what is expensive

Cost estimates are from this project's own runs (see the **Cost** line on each scorecard).

### Cheap and safe (do freely)

- Reading files, `grep`, running `test_contract.mjs` and `test_determinism.mjs` (about 1 minute).
- Editing prose in the paper, `README.md`, `AGENTS.md`, `DESIGN.md`.
- Re-running `plot.py` on existing JSON (seconds) and rebuilding the PDF (under a minute).
- A single targeted sim run or a 10-seed spot check (a minute or two).

### Moderate (do when the Must list needs it)

- One sweep family (`run_sweeps.mjs cycle`, `maps`, `slug4` or `scaling`): roughly 5–25 minutes on 4 cores. Re-run **only** the families whose code or parameters changed. Never re-run `all` by reflex.
- Adding a new sweep or condition: keep it to 10 seeds (20 where a paired comparison needs power), and the smallest grid that answers the question.

### Expensive (the loop's main cost; budget it)

- **The review panel.** Six agents, each reading the whole repo and running some code. This is most of the tokens in an iteration (on the order of 1–2 M tokens and 20–40 minutes per panel). That is why the iteration cap is the main cost control.
- Reviewers are told to keep their own compute modest (a few minutes each) and to reuse committed results.
- Don't run extra panels to "check" a score. One panel per iteration; noise is handled by the plateau rule, not by re-rolling.

### Not safe without asking the author

- Changing the goal, the venues, the rubric, or the stop rules mid-loop. A rubric change breaks comparability with earlier columns.
- Anything outside this repository: pushing to `slugbot` or `slugbot_redux`, posting publicly, submitting anywhere.
- Deleting archived reviews or rewriting history on `main`.

## Files

| File | Role |
| --- | --- |
| `RECURSION.md` | This method note |
| `SCORES.md` | The score vector per iteration (generated table) |
| `reviews/RUBRIC.md` | The 12 criteria, anchors, venue bars |
| `reviews/BRIEF.md` | The shared brief every reviewer reads |
| `reviews/iter_NN/` | That iteration's six reviews, `SCORECARD.md`, `RESPONSE.md` (the response the reviewers saw) and `SNAPSHOT` |
| `reviews/scores.json` | Raw and final vectors, recommendations, venue checks |
| `reviews/archive/v1`, `reviews/archive/v2` | The earlier projects' reviews, unedited |
| `tools/score.py` | Parses the reviews, writes scorecards and `SCORES.md` |
| `tools/snapshot_for_review.sh` | Makes the reviewers' read-only snapshot without score files |
