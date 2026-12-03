# Response to the iteration 02 review

*Iteration 03 of the recursive loop. The review being answered is in [`iter_02/`](iter_02/). The Postdoc's plan (M1–M7, S1–S6, N1–N4) is the to-do list. All numbers come from `paper/generated/numbers.tex` at this commit. Every new experiment was pre-registered in [`experiments/PREREG_iter03.md`](../experiments/PREREG_iter03.md) and committed before it ran (commit d6915a7). The only exception is one smoke-test run per new mode. The paper now has a table that lists every iteration 02 and 03 prediction with its verdict (Table `tab:prereg`). The previous response is at [`iter_02/RESPONSE.md`](iter_02/RESPONSE.md).*

## Must

**M1. Text truth pass.** Done.
- **(a) Seed count.** `\robSeeds` is now set in `tab_robust()`. `plot.py` asserts that every row of the robustness and dim tables has that many seeds.
- **(b) Feeding sentence.** Rewritten.
- **(c) Memory length.** "A second or more" is replaced by "a few seconds", with a note that lifetimes of 1 and 8 s each cost 6–8 points.
- **(d) Broadcast claim.** The abstract now states the 4–9 point cost.
- **(e) "Built only from contact".** Removed. The title is now "Body Maps Gossiped Along Contacts". The text says the maps use compass bearings.
- **(f) Wording fixes at `:79`, `:93`, `:159` and "no map":**
  - `:79` now says centers win by firing first, not faster.
  - `:93` now reads "touch-only steering".
  - `:159` is reconciled with the mechanism result.
- **(g) Wording.** "Hardware-honest" is now "hardware-motivated".
- **(h) Collective-sensing sentence.** Rewritten around the new controls (M2).
- **(i) Stalk share.** The realized share is reported from held-out runs: 7% of dispersing robots, and no stalk at all in 24% of runs. This appears in Sec. 5 and in Table 3.
- **(j) `CITATION.cff`.** Now says v3.

**M2. Dim-lamp controls that can fail.** Done (N = 20 and 50, 20 seeds, pre-registered).
- **Pooling beats both controls.** With the plane fit, 52% of the swarm culminates.
  - Against robots that each follow their own temporal gradient, with maps unchanged (`dimind`): 29%, a paired gap of −23 points.
  - Against a fit to levels shuffled across the map (`dimperm`): 12%.
  - "The body senses collectively" is replaced by "the slug uses its pooled readings", and that sentence cites these controls.
- **Steepness axis.** Gradient gain was varied over 0.5, 1 and 2.
  - The lone robot's lead shrinks on the half gradient (59% vs 40%).
  - It also shrinks on the double gradient (+12.5), so the lead does not follow steepness in any simple way.
  - At no steepness tested does the slug win.

**M3. Headline at buildable settings.** Done.
- **(a) Broadcast at every N, 20 seeds.** The paired change is −5.5, −7.1, −4.1 and −8.9 points at N = 20, 35, 50 and 80. It is within ±10 points only at N = 50. The abstract says so.
- **(b) Everything at once.** Own maps lose 19–20 points against the default. Touch-only steering under the same stresses is a further 16–19 points worse (both rows are in the table).
- **(c) Mechanism contrasts under broadcast at N = 50.** Exact positions +4.4, remembered contact body +1.0, members in contact only −17.4, touch-only −29.8. The ordering holds.

**M4. A task one robot cannot solve.** Not done. Occlusion and a k-robot site are listed as open problem 1. What we did instead was make the dim-lamp test able to fail (M2) and vary its steepness. Both kept the honest answer: the lone robot wins.

**M5. Tuning and seed confound.** Done.
- **Tuning disclosure.** The Methods now say that the constants were set by hand in v1–v2 by watching runs on seeds 11–110, and that nothing was tuned in iterations 01–03.
- **Held-out seeds.** Seeds 121–220 were declared held out before running `default`, `oraclepos`, `oraclewin` and `nomap` at four N.
  - Own maps against touch-only: −32.7 (original seeds: −33.8).
  - Exact positions against own maps: −0.7 (original: −5.0).
  - So the 5-point lead own maps had over the oracle is most likely a seed artifact, which answers open question 3.

**M6. Membership vs smoothing.** Done. The answer changed the story.
- The new `oraclelp` arm keeps the touching component with no memory and low-pass filters its center over T. It recovers about as much as the remembered component (−8.6 vs −5.8 points against own maps). The two differ by −2.8 ± 5.6, which is not distinguishable.
- The paper no longer says membership is what matters. It now says the maps supply a center that does not jump when contacts flicker, and that memory and smoothing both provide it.
- Not done: the matched-timeout membership oracle.

**M7. Positioning.** Partly done. Three references were added, each checked on a repository page:
- Turgut et al. 2008 (heading-sharing flocking)
- Beal, Pianini and Viroli 2015 (aggregate programming)
- Gilpin's 2012 MIT thesis (shape formation by self-disassembly in programmable matter)

The paper states how this work differs from each. Not added:
- Bjerknes et al.'s emergent taxis paper: we could not confirm its DOI.
- A Pebbles or Miche journal article: no publisher record was found.

## Should

- **S1 Bench measurement.** Not done. There is no hardware.
- **S2 Pairing protocol and spatial compass field.** Not done.
- **S3 Statistics.** Partly done.
  - CIs now use t quantiles at every n.
  - A pre-registration scorecard table is in the paper.
  - Not done: Holm correction and CMH.
- **S4 Restructure.** Not done beyond iteration 02.
- **S5 Feeding.** Done.
  - A richer start (6 patches, 4× longer) costs −6.0 points (CI −12.4 to +0.3).
  - The first pacemaker appears at 32 s against 31 s, because robots that never reach a patch starve on schedule. The paper says this does not yet test starvation as the trigger.
- **S6 Slug-phase airtime.** Partly done.
  - A metric (`bytesSlug`) is added to the harness. The broadcast rows predate it.
  - The paper now says the airtime figures are averages over the whole run.

## Nice

N1–N4: not done.

## Other changes

- New sweep families: `cycle_held`, plus new conditions in `cycle_dim`, `cycle_robust` and `cycle_mech`.
- `run_ckpt.mjs` now takes `H` for the held-out seeds.
- The site's abstract and captions are regenerated by `tools/build_site.py`.
- The contract test passes.
