# The pool, and the claim the repo is allowed to make

## Wording

The sentence for the write-up is: **the bench as reconstructed has no discriminative power.**
Not "the shadow hypothesis fails". The object that would test the hypothesis cannot be built
from what is published, so a failure of this reconstruction is not a failure of the claim.

## What would settle it

One paragraph, no hedging: publish the core curve's harmonic content, meaning the twelve
Fourier coefficients of the m = 3 core (or the published parameters that generate them), and
the letter-to-orientation correspondence. With those, an object can be constructed that is
the paper's object rather than one reading of its figure, the same family null can be run
against it, and the question becomes answerable. Without them, every reconstruction is a
different object, and the numbers belong to the reconstruction.

## The pool

One fixed object, one pool, every script matched against the same pool. Built here as 40
orientations on a Fibonacci grid times 10 parameter samples jittered around the fixed object,
400 shadows, mean ink fraction 0.151, stored as packed rasters with boundary indices in
`pool_fixed.npz`.

First set against it, Phoenician: mean distance from a letter to its nearest pool shadow
3.19. That number is not yet interpretable, because it has no same-size null beside it: the
family null for a 400-shadow pool has to be built the same way, from random objects, and
that is the next run. Reporting it alone would be exactly the mistake the last three rounds
have been unpicking.

The pool is thinner than intended, mean ink 0.151 against the 0.28 of the hand-built fixed
object, because the parameter jitter and the wider orientation grid include thin views. That
has to be fixed before the sweep, since a pool of thin ribbons reproduces the family problem
the fixed object was meant to solve.

## The pool-draw null, as specified, and why it cannot fail yet

Assigned shadow against a uniformly random other member of the same 400-member pool, which
cancels every distributional property of the pool exactly:

- assigned mean distance 3.24, pool mean 5.83
- mean z +1.96
- 86 per cent of letters closer to their assigned member than to the pool mean
- 22 distinct pool members used, no collapse

That passes, and it cannot fail, because the one-to-one assignment is free over 400 members
and will always choose a near one. The number is real and it is not evidence: a test that
cannot fail is not a test. Making it fail-able needs the correspondence fixed in advance,
which is the published letter-to-orientation table the paper says it never recovered, or a
held-out form of the question: is a letter closer to its own assigned shadow than to the
shadows assigned to the other letters. That second form can be run without the table and is
the next thing to run.

Pool ink distribution: mean 0.151, tenth percentile 0.133, ninetieth 0.163, against 0.28 for
the hand-built object. The pool is one family, but a thinner one than the object, so the
jitter is dragging in views that are not lobes and has to be tightened before the sweep.

## The jitter is not what thins the pool

Tested directly, 40 orientations by 10 samples:

| parameter jitter | ink mean | p10 | p90 |
|---|---|---|---|
| 0.00 | 0.152 | 0.135 | 0.163 |
| 0.03 | 0.151 | 0.133 | 0.164 |
| 0.06 | 0.151 | 0.133 | 0.164 |

Identical. The jitter does nothing to the ink, so my earlier reading, that the jitter was
dragging in non-lobe views, was wrong and is corrected here. The thinness comes from the
orientation grid: at 40 orientations the pool averages 0.152, where the same object at the
paper's 27 orientations averages 0.28.

That is itself evidence about the object. In figure 1 every one of the paper's 27 views is a
fat lobe; in my reconstruction the ink ranges from 0.06 to 0.33 across orientations, so the
silhouette collapses toward edge-on. The paper's object is fat from every direction, and mine
is not, which is another way of saying it is not the paper's object and the missing
parameters are the core curve's harmonics.

## Correction: the pool is one family, and my "0.28 against 0.15" was two normalisations

Measured under the evaluation normalisation, boundary re-centring and unit RMS on the
boundary, which is what every score uses:

- the fixed object's own 27 views: ink min 0.131, tenth percentile 0.133, mean 0.152
- the pool before filtering, 800 views: mean 0.151
- the pool after filtering: 721 kept, mean 0.154, p10 0.140, p90 0.164

So the pool and the object are the same family. My earlier statement that the object averages
0.28 and the pool 0.15 compared a non-renormalised render of the object against a
renormalised pool, which is the same apples-to-oranges error as the fit-versus-evaluation
mismatch, and it is withdrawn. The claim that my object collapses edge-on where the paper's
does not was built on that error and is withdrawn with it.

## The filter, as a stated choice

Threshold: the tenth percentile of the object's own 27-view ink distribution, 0.133. Applied
to a pool of 80 orientations by 10 samples, 800 views. Kept 721, rejected 79. The rejected
views are concentrated at orientation indices 31 to 46, the band where the loop is seen close
to edge-on, and 78 of the 80 orientation indices survive somewhere in the pool.

721 views is enough for any inventory in the corpus, so the threshold does not need lowering
for the large sets. If a set larger than 721 signs appears, the pool is raised by adding
orientations, not by lowering the threshold.
