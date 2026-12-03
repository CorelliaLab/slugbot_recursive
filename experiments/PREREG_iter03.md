# Pre-registration, iteration 03 (written before the runs below)

Written 2026-12-03, after the iteration 02 review and before any run of the conditions named here, except one smoke-test run of each new mode at N = 20, seed 11, to check that it executes. The primary endpoint is unchanged: culminated share at 600 s, paired by (N, seed). Equivalence margin: ±10 points (paired 90% CI). CIs use t quantiles.

## Held-out seeds
Seeds 121–220 (the second ten of `SEEDS20`) are declared held out from now on. All parameters were set in v1–v2 by hand on seeds 11–110 or earlier; nothing in iteration 03 is tuned. `default`, `oraclepos`, `oraclewin` and `nomap` are rerun on 121–220 at N = 20, 35, 50 and 80. Prediction: own maps beat touch-only steering by more than 20 points on the held-out seeds too, and own maps vs `oraclepos` is within ±10 points (if so, the ~5-point lead on the original seeds is called a likely seed artifact).

## Dim lamp: controls that can fail (`cycle_dim`, N = 20 and 50, 20 seeds)
- `dimind`: maps unchanged, but each slug robot steers on its own temporal gradient (run and tumble on its heading). If the body senses collectively, `dim` > `dimind`.
- `dimperm`: plane fit on light levels shuffled across map members. Prediction: `dim` > `dimperm`.
- Steepness axis: gradient gain 0.5, 1 and 2 for `dim`, `dimind` and `dimphoto`. Prediction: the lone robot's lead over `dim` shrinks as the gradient gets shallower. If `dim` ≤ `dimind` at the default gain, the sentence about collective sensing is withdrawn.

## Buildable radio at every size, and everything at once
- `bcast` (1 Hz broadcast, T = 8 s) with `default` at N = 35 and 80, 20 seeds (N = 20 and 50 exist). Reported per N with the equivalence verdict.
- `combo` (broadcast + neighbour deafness + 15° compass bias + 5% pairing error + 30 r lamp with 30° noise) for own maps and `combonomap` for touch-only steering, N = 20 and 50, 20 seeds. Prediction: own maps still beat touch-only under combo by more than 10 points.
- Under broadcast at N = 50 (20 seeds): `bcastnomap`, `bcastpos`, `bcastposc`, `bcastwin`. Prediction: the ordering own ≈ pos ≈ win ≫ posc, nomap holds.

## Mechanism: smoothing vs membership
`oraclelp`: the touching component with no memory, COM low-pass filtered with τ = 4 s (N = 20, 35, 50, 80; 10 seeds). If smoothing alone explained the memory result, `oraclelp` ≈ `oraclewin`; if membership matters, `oraclelp` < `oraclewin`.

## Feeding
`feed`: 6 patches, each lasting 4 times longer. Reported descriptively (time of first pacemaker, culminated share).

## Stalk share
The realized stalk share among dispersing robots (`stalkFrac`) is reported from the held-out default runs; no prediction.
