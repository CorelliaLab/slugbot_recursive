# Reviewer brief (shared by all reviewers, every iteration)

You are reviewing a research **perspective** submitted for review. The submission is the **entire repository** at the snapshot path you were given, not just the PDF:

- the paper: `paper/slugbot.tex` (compiled to `paper/slugbot-perspective.pdf`; every number is a macro from `paper/generated/numbers.tex`)
- simulations `sims/*.html` (the headline is `sims/v4-relay-cycle.html`), experiments and results in `experiments/`, hardware in `hardware/`, the project site in `site/`
- `AGENTS.md`, `README.md`, `HOW_TO_REVIEW.md` (optional advice), licenses, `CITATION.cff`
- `reviews/RESPONSE.md`: the authors' answers to the previous round of review. Earlier reviews are in `reviews/iter_*/` and `reviews/archive/`. A good review checks whether the response holds up, as well as looking for new problems.

The authors intend to submit to **ANTS / DARS** (full paper) and, as a fallback, **Frontiers in Robotics and AI** (perspective article). Judge it by the standard of those venues. Ignore formatting and page limits: content only.

## Ground rules

- **Read-only.** Don't modify the snapshot. Write only your own review file. Scratch files go in `/tmp/scratch-<yourname>/`.
- No web access. Node 22, Python 3 with numpy and matplotlib, and pdflatex are installed. A full life-cycle run takes about 10–60 s; `node experiments/run_sweeps.mjs <family> --jobs 4` runs a whole family.
- **Ground every criticism in evidence:** `file:line`, paper section, equation or figure, or a command you ran and its output. If you didn't verify something, say so.
- You may run code to check claims. Keep compute modest: about 10 minutes of runs at most. Reuse committed results where you can.
- Stay in persona, but be **truthful**: no invented facts, citations or results. Mark citations you recall but cannot check as "from memory".
- Don't read other reviewers' files for this round.

## Required review format

```
# <Persona> — Review of "<title>"
**Reviewer:** <persona> · **Recommendation:** <Accept | Minor revision | Major revision | Reject> · **Confidence:** <1–5> / 5
## Summary
## Strengths
## Weaknesses            (numbered; each tagged [critical]/[major]/[minor], with evidence)
## Requests for the next version
## Questions for the authors
## <Persona-specific section(s)>
## Rubric scores
```

Length: roughly 1,200–2,200 words.

## Rubric scores (required, last section)

Score **your two criteria** from `reviews/RUBRIC.md` (read it), whole numbers 0–10, using its anchors. Score the repository as it stands, not its potential. Use exactly this table:

```
## Rubric scores
| ID | Criterion | Score | Reason |
| --- | --- | --- | --- |
| XX | <criterion> | N | One line: the main thing that set this score. |
| YY | <criterion> | N | One line. |
```

Your criteria: Advisor A1, A2 · Reviewer 2 R1, R2 · Champion C1, C2 · Builder B1, B2 · Naturalist N1, N2.
