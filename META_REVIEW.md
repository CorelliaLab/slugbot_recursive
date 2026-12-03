# META REVIEW: how the recursive loop went

*Claude's own read on the "gradient descent on a paper" loop described in [`RECURSION.md`](RECURSION.md), written 2026-12-03 after the stop rule fired. Part 1 covers the outcome. Part 2 covers how to improve the process. Part 3 is a teaching section for researchers who used an AI to do the writing. It is meant to seed a later `skills.md`.*

---

## Part 1. How it went

| Iteration | 00 (baseline) | 01 | 02 | 03 |
| --- | ---: | ---: | ---: | ---: |
| Roll-up (0–10) | 5.50 | 5.92 | 6.08 | 6.17 |
| Δ | — | +0.42 | +0.17 | +0.08 |

The loop stopped on the plateau rule after iteration 03. Neither venue bar was met. The Frontiers perspective bar is 6.5, and Reviewer 2 recommended Reject in every round. Full vectors are in [`SCORES.md`](SCORES.md).

**In short, it went well, just not the way a score chart makes it look.** The useful output was not the +0.67. It was two findings that a single writing pass would not have produced. The paper now states both of them plainly.

### What worked

- **The loop found things a single pass would have missed.**
  - A lone robot heading for the lamp on its own sensor beats the swarm on the benchmark (iteration 02).
  - The "remembered membership" claim did not survive a held-out-seed control, and the paper retracted it (iteration 03).
- **The vector did its job.** The roll-up hid real movement. N2 rose from 5 to 7 and P1 from 4 to 6, while R1 and B2 stayed stuck. That pattern shows which problems are about writing and which are about the science.
- **The stop rules saved tokens.** Each panel cost roughly 1M tokens. The loop quit once the gains fell below the noise floor (about ±0.3), so it did not keep polishing.
- **The archive is reusable.** Every review, response and scorecard sits in `reviews/iter_NN/`, so the next project can start from data instead of memory.

### What didn't

- **The gains faded fast** (+0.42, then +0.17, then +0.08). This looks like the limit of what the writer agent could do, not the limit of the ideas.
- **Promised edits didn't land.** In iteration 03 the Advisor found four "Done" items in `RESPONSE.md` whose phrases were still in the text. Examples are "from physical contact alone", "hardware-honest" and "the body senses collectively". That cost points on A1 and P1 for reasons that had nothing to do with the science. It is a process failure.
- **One persona acted as a constant.** Reviewer 2's bar was "a task the collective must win, with occlusion". That is new research, not a revision. So R1 and the Reject could not move, whatever the writer did.
- **Reviewer noise is about the same size as the late gains.** A Δ of +0.08 can't be told apart from zero. The plateau rule handles this correctly, but the last two columns should not be read as progress.

### The author's pushback, and why I mostly agree

vdev disagreed with two recurring complaints:

1. **"Robot bodies block the lamp" (no occlusion).** If the lamp hangs above the cells, bodies don't shade one another, and the complaint doesn't hold. I agree with the physics. One caveat: **the paper never says where the lamp is.** The sim places it as a point on the arena plane with a 60 r range. The hardware design uses four phototransistors at 90° to read the lamp's *bearing*, which only makes sense if the light arrives from the side. A careful reviewer could reasonably infer that the lamp sits in the plane. The cheap fix is one sentence and a figure note giving the lamp's height and elevation angle. That turns a "major" into a non-issue. It is also the clearest example of why Part 2 proposes a premise check.
2. **"No bench data."** There is no hardware, and this is a perspective article. Asking for bench numbers is out of scope. The right response is to label every hardware number as an estimate, which the design notes mostly already do, and then decline the request with that reason.

Rescoring with both complaints set aside plausibly puts the paper near the 6.5 Frontiers bar.

### The caution about self-grading

**Re-scoring in our own favor is exactly how a self-graded loop fools itself.** The reviewers, the writer and this meta-reviewer are all the same model. "Probably near 6.5" is a fair estimate. It is not a pass. Only a reader outside the loop can confirm it: a person, or a different model with no access to the history.

---

## Part 2. How to improve the review process

Ordered by how much ground I think each one buys back for its cost.

1. **An edit-landed verification pass (cheap, high value).** After revising and before freezing the snapshot, extract every "Done" claim in `RESPONSE.md` along with its before and after phrases. Then grep the `.tex` and the PDF text for them. Any hit blocks the freeze. This is a script plus a checklist, not another agent. It would have saved most of what iteration 03 lost on A1 and P1.
2. **Track cost against gain (cheap).** We logged scores carefully but costs only loosely, so the stop rule could only see score, not what each point cost. Here is what the scorecards' **Cost** lines recorded:

   | Iteration | Δ roll-up | Review-panel tokens | Wall time | Compute |
   | --- | ---: | --- | --- | --- |
   | 01 | +0.42 | ~0.8M | ~1.5 h (panel) | sweeps ~3 h on 4 cores |
   | 02 | +0.17 | ~0.9M | not recorded | ~920 runs, ~2.5 h on 4 cores |
   | 03 | +0.08 | not recorded | not recorded | ~1,100 runs |

   **The writer's side was never recorded in any iteration.** That means the tokens and hours spent revising, and the human time spent reading and steering, are missing. From what was logged, the panel cost alone went from about 0.5 points per million tokens in iteration 01 to about 0.2 in iteration 02. Iteration 03 almost certainly did worse. The fix: `tools/score.py` takes required `--tokens`, `--hours` and `--human-min` arguments for both the writer and the panel, writes them into `scores.json`, and `SCORES.md` shows a **points per M tokens** row. A cost-aware stop rule could then say something like "stop when a round buys less than 0.1 points per million tokens", next to the plateau rule.
3. **A premise check on reviewer complaints (cheap).** Before acting on a major item, ask what physical or scope assumption the complaint rests on, and whether the paper states the opposite. If the paper is silent, fix the silence (as with the lamp geometry). If the complaint is out of scope (as with bench data), decline it in `RESPONSE.md` with a reason. The Postdoc already verifies facts, so extend its table with a **Premise** column: valid / wrong premise / out of scope. Only valid items should count against the score.
4. **A fresh outside reviewer at the end (moderate).** Run one review by a different model family, or by a human colleague, on the final snapshot only, with no history. It doesn't need to be in every round. Its job is to calibrate the in-loop score, not to steer.
5. **Name the shared blind spots.** A writer and reviewer from the same model agree on what "sounds rigorous" and miss the same things. Candidates seen here:
   - Neither side asked where the lamp physically is.
   - Both treated more controls as better, with no stop on scope.
   - Both kept to phrase-level edits that a grep could have checked.

   Countermeasures: a persona whose only job is to list *unstated physical assumptions*; one human-written review question per round; or the outside reviewer above.
6. **Split "revision" from "new research" in the Must list.** Mark each Must item **R** (revision: wording, an existing analysis, a scope statement) or **N** (new research: a new task, new hardware). The loop does R items. N items go to a "next paper" list and are not counted against this paper's score. This keeps one persona from becoming a constant.
7. **Average out noise where it matters.** Keep one panel per iteration. But when a stop or pass decision depends on a number within 0.3 of a bar, re-run only the two or three personas nearest the bar and average them. That is cheaper than a full panel, and it avoids stopping or declaring a pass on noise.
8. **Use cheaper differential reviews between full panels.** For a round that only changes wording, have the Postdoc re-review just the diff against the last Must list instead of convening six agents. Save full panels for rounds that change results.

---

## Part 3. What a human researcher learns from this loop

*For researchers who let an AI do the drafting. You didn't write the sentences, but you did make the decisions, and that is where most of the learning sits. Each skill below has a short label so it can later become an entry in an augmented `skills.md`.*

### Skills you would have practiced

| # | Skill | What the loop made you do | How it changes the next paper |
| --- | --- | --- | --- |
| S1 | **Claims ledger** | Match every claim in the abstract to the number that backs it. Three rounds of "the words say more than the numbers" teach this. | Write the claims table *before* the prose. Each claim gets one line: evidence, control, effect size, caveat. |
| S2 | **Dumbest baseline first** | Find out that a lone robot heading for the lamp beats the swarm. | Run the simplest non-collective baseline in week one, before building the story around the collective. |
| S3 | **Held-out evaluation** | See a headline drop from 59% to 51% on seeds that weren't used for tuning. | Split tuning and reporting seeds from day one, and report the held-out number. |
| S4 | **Reading a review as a gradient** | Triage Must, Should and Nice, and pick the step that moves the most criteria per hour. | Treat critique as a direction to move in, not a verdict. Ask which change moves the most criteria for the least effort. |
| S5 | **Premise checking** | Disagree with occlusion and bench data, with reasons. | Before accepting a criticism, name the assumption under it. Fix what the paper leaves unsaid. Decline what is out of scope, in writing. |
| S6 | **A response letter is a contract** | See "Done" items that weren't done cost points. | Never write "Done" without checking the final text. Grep the PDF for every phrase you said you removed. |
| S7 | **Telling noise from signal** | Learn that a ±1 move on one criterion, or +0.08 overall, isn't evidence. | Before reacting to a score or a reviewer's mood, ask how large the noise is. |
| S8 | **Knowing when to stop** | Watch the gains fade and accept a plateau rule set in advance. | Set the stop criteria and the venue bar before you start revising, not when you are tired. Log what each round costs (your hours too), so you stop on cost per point, not just on score. |
| S9 | **Scoping to the venue** | Separate what a perspective needs from what a full paper needs. | Choose the venue first. Its bar decides which experiments are required and which belong to the next paper. |
| S10 | **Honest negatives as a strength** | Put "neither benchmark needs the collective yet" in the abstract and see it hold up. | Report the negative result early and plainly. Reviewers trust everything else more. |

### How your thinking should shift

- **From "write, then defend" to "pick the venue bar, list the claims, run the baselines, then write."** Almost every point the loop won back came from evidence. Very few came from better prose.
- **From "the reviewer is right or wrong" to "what does the reviewer believe about my setup?"** The lamp complaint was mostly a gap in what the paper said, not an error in the science.
- **From a single score to a profile.** The criteria that stay stuck (here R1 and B2) are your research agenda. The ones that move are your writing agenda.
- **Treat the AI as a fast, consistent junior with your own blind spots.** It will execute a plan faithfully and miss what you also miss. Use it for breadth and speed, and get an outside eye for calibration.

### Keeping the learning when the AI writes the prose

Delegating the writing risks delegating the thinking. Some low-cost ways to keep the thinking:

- **Write the abstract and the claims ledger yourself**, even roughly, before each revision round. Then compare them with what the AI wrote.
- **Write the Must-list triage yourself:** do / decline / next paper, one line each. Let the AI carry out your choices.
- **Predict the scores before you open the scorecard.** Your misses show where your model of the reviewers is off.
- **Draft the declines yourself.** A decline with a reason is the most demanding thing to write in a response letter, and the most instructive.

### Seed for a future `skills.md`

These are candidate entries to expand later, after this document has been read:

- `claims-ledger`: build and check a claim → evidence → control → caveat table before drafting.
- `baseline-first`: find and run the simplest non-collective (or non-novel) baseline before the main experiment.
- `response-contract-check`: grep the final text for every "Done" item in a response letter.
- `premise-check`: classify each reviewer complaint as valid / wrong premise / out of scope, with evidence.
- `noise-aware-scoring`: estimate reviewer noise and refuse to act on changes below it.
- `cost-per-point`: log writer and reviewer tokens, hours and human minutes each round, and stop when the points bought per unit of cost fall below a set floor.
- `stop-rules-up-front`: set the venue bar, iteration cap and plateau threshold before revising.
- `revision-vs-research-split`: tag Must items R or N, and route N items to a next-paper list.
