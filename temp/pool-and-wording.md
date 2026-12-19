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
