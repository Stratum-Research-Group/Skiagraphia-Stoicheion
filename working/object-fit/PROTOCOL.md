# Fitting the two pieces the paper says are missing

The paper's section 9 says the object cannot be rebuilt from the published description
because two things are absent: the core curve's harmonic content, and the
letter-to-orientation table. Both are reconstructable by fitting. This is the protocol for
that fit, with the control that decides whether the result means anything.

Code: `temp/bench/fit_object.py`. Results: this directory, one JSON per run.

## 1. What is being fitted, and what a fit alone proves

**The harmonics.** The core is a closed planar Fourier curve with m harmonics in x and y.
The published description fixes the form and the count, K = 4m + 7 = 19 at m = 3, and
prints no coefficient values. The fit searches those 4m coefficients together with the
radius, taper, twist, scale and centroid.

**The table.** The 27 orientations are a fixed geometric grid. The correspondence from
letters to orientations is the assignment the fit returns: a one-to-one map, solved by
Hungarian assignment inside every objective evaluation, never by per-letter argmin. The
one-to-one constraint is not optional; without it the optimiser collapses the shadow set
and reports a high score that is a property of the collapse.

**Why a fit alone proves nothing.** A 19-parameter object fitted to 27 letters will beat
random objects almost by construction. That comparison is what the paper currently
reports, and it cannot carry the claim. What can: fit the same 19 parameters, with the
same optimiser and the same evaluation budget, to a bank of random letters, and see
whether the real-letter fit does better than fits to squiggles. If it does not, the fit
has no discriminative power and the table it produces is noise.

## 2. Gates, stated before the numbers

| gate | what it asks | pass |
| --- | --- | --- |
| **G1 machinery** | the objective, rasteriser, projection and assignment are exact | at the true theta, mean matched distance is 0 and the table is the identity |
| **G2 local recovery** | the fitter climbs when it starts near the answer | theta + N(0, 0.05) keeps top-1 at 27/27 |
| **G3 global recovery** | the fitter finds the answer from a cold start at budget B | objective at or below 0.10 x the shadow floor, and top-1 = 27/27 |
| **G4 fitted-null separation** | the real-letter fit beats fits to squiggles | z <= -2.0 and the object beats every fitted null; with K nulls the smallest attainable p is 1/(1+K), so K >= 19 is the minimum for p <= 0.05 |
| **G5 table stability** | the table is a property of the object, not of the seed | three seeds, pairwise agreement of the 27 assignments >= 0.90 |

G1 and G2 are measured (section 3). G3 is the one that calibrates the real run: a fit at
a budget that cannot recover a known object says nothing about letters. G4 and G5 are the
claims themselves.

The shadow floor is the median Chamfer between two distinct shadows of the true object.
It is the scale of a wrong match: 6.58 on the synthetic bank. A correct fit scores 0.

## 3. Measured so far (synthetic, seed 0)

Letters are the shadows of a known object, so recovery has a right answer.

| budget | evaluations | objective | fraction of floor | top-1 |
| --- | --- | --- | --- | --- |
| 40 | 152 | 2.479 | 0.377 | 0/27 |
| 152 | 228 | 2.333 | 0.354 | 25/27 |
| 800 | 836 | 2.333 | 0.354 | 25/27 |
| 1400 | 1444 | 1.776 | 0.270 | 27/27 |

At the true theta the objective is exactly 0 and the table is the identity, so the
machinery is right. A perturbation of sigma 0.05 keeps 27/27 at an objective of 0.30 to
0.65. Cold starts need more than 1400 evaluations to reach 0.27 of the floor.

**Two findings that change how the paper's numbers should be read.**

First, top-1 saturates before the fit is good. At 228 evaluations the fit assigns 25 of 27
letters to their own orientations while sitting at 0.354 of the floor, which is nowhere
near the truth. Top-1 is not a measure of fit quality; the objective is. The paper's
headline is top-1.

Second, the objective plateaus between 228 and 836 evaluations at exactly the same value,
then drops. The search is not smoothly improving with budget; it sits at a local optimum
until it escapes. Any single-budget result is therefore a statement about one landing
point, not about the object.

Run files: `fit_object-synthetic-b{40,152,800,1400}-s0.json`.

## 4. What the real run has to do, in order

1. Calibrate on synthetic letters until G3 passes: `--mode synthetic --nulls 0` at 3000,
   10000 and 30000. The budget that reaches 0.10 of the floor is the budget the real arm
   uses.
2. Fit the real bank at that budget, three seeds (G5).
3. Fit K = 19 random banks at the same budget and the same optimiser settings (G4).
4. Report the objective, the z, the p with its floor, and the table with its seed
   agreement. Nothing else goes in the paper.

Runtime here is about 70 ms per evaluation, so the object arm at 3000 is about 4 minutes
and a 19-null sweep at that budget is about 70 minutes. The sandbox caps a single call at
two minutes, so the sweep is a machine job, not a chat job.

## 5. What each outcome does to the paper

- **G3 fails at every affordable budget.** The fit is not a fit. The honest sentence stays
  the current one: the bench as reconstructed has no discriminative power, and the reason
  is that the object cannot be recovered at the budget reported.
- **G4 fails with G3 passing.** The object is recoverable but is not special: fits to
  squiggles do as well. The paper says so, and the shadow hypothesis loses its only
  geometric support.
- **G4 passes.** The object's harmonic content is recoverable and the correspondence to
  letters is better than a fitted null. That is a real result and the paper leads with it,
  at the strength the numbers give it.
- **G5 fails with G4 passing.** The correspondence is not stable, so there is no table to
  publish; report the separation and say the table is under-determined.

## 6. What this cannot settle

- The glyph bank is not in the repo. `temp/data/glyphs/*.npz` is absent and the pipeline
  that builds it from the pinned fonts is not committed, so a clone cannot run the real
  arm. Either the builder or the bank with its hash goes in before the paper claims the
  bench is reproducible.
- The typeface confound, the 128 x 128 readout and the single fold are unchanged by any of
  this; the fit does not touch them.
- A passing fit is a statement about this object family and these letterforms. It is not a
  statement that any script was produced this way.

## 7. Commands

```
# machinery and local recovery (seconds)
python3 temp/bench/fit_object.py --mode synthetic --budget 40 --nulls 0 --seed 0

# budget calibration, in order, until G3 passes
python3 temp/bench/fit_object.py --mode synthetic --budget 3000  --nulls 0 --seed 0
python3 temp/bench/fit_object.py --mode synthetic --budget 10000 --nulls 0 --seed 0
python3 temp/bench/fit_object.py --mode synthetic --budget 30000 --nulls 0 --seed 0

# the real arm, three seeds
python3 temp/bench/fit_object.py --mode real --glyphs temp/data/glyphs/Phoenician.npz \
    --budget <calibrated> --nulls 0 --seed 0
python3 temp/bench/fit_object.py --mode real --glyphs temp/data/glyphs/Phoenician.npz \
    --budget <calibrated> --nulls 19 --seed 0
```
