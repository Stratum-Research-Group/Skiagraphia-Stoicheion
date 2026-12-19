# The object, two arms

## Arm two first, because it is the honest one: a fixed object, never fitted

Reconstructed by hand from figure 1 and the description: tube radius 0.55 on a core loop of
amplitude about 1.0, taper 0.25, twist 0.9, aspect 0.38, 27 orientations unchanged.

Silhouettes: fat blobs, ink fraction 0.21 to 0.33, mean 0.28, against the paper's fat lobes
at about a third. Right family by mass. But they do not carry the paper's C-shaped cusp. That
cusp needs the loop's inner limb to stay visible through the silhouette, which constrains the
radius-to-loop ratio from both sides, and the published description does not give the core
curve's harmonic content, so the cusp cannot be reconstructed from it. That is a
reproducibility finding about the paper, not about this code: K = 19, aspect 0.38 and the 27
orientations do not determine the object's shape, and the missing parameters are the core
curve's harmonics.

Scoring Phoenician against the fixed object, boundary normalisation on both sides:

- top-1 0.136
- mean z-score of the assigned shadow against 200 random closed curves: -0.57
- fraction of letters whose own shadow beats the squiggle mean: 0.32

Compare the thin fitted object: z -2.86, fraction 0.18. So the family fix moves the object
from far wrong to nearly neutral, and it is still on the wrong side of the squiggle baseline.

## Arm one, the fitted object confined to the lobe family

Not yet run. Bound to be changed: radius against core amplitude raised so the fit cannot
choose ribbons, which is where it went when the bound allowed it. Prediction, stated before
the run: if the fitted arm scores better than the fixed arm, the gap is the object's freedom
and not the letters, and it belongs in the write-up as a finding about the method.

## Where that leaves the bench

No set beats the squiggle baseline in either arm so far. Until one does, no per-set top-1
is interpretable, and the block-versus-curve question stays unasked.

## The family null, replacing the squiggle as the gate

A squiggle is a thin curve and a letter is a thin stroke, so a lobe-family object can never
beat that baseline. The null is now 200 random objects from the same parameter space, their
27 shadows each, boundary normalisation on both sides, and the question is whether a letter's
assigned shadow from the object in hand is closer than a shadow from a random object.

Mean z-score of the assigned shadow against that null, per letter:

| object | top-1 | mean z vs family null | letters closer than the null mean |
|---|---|---|---|
| thin object, fitted under the old metric | 0.136 | -5.01 | 0.09 |
| fixed lobe object, hand-built from the figure | 0.136 | -3.49 | 0.32 |
| lobe object refitted under the evaluation metric | 0.273 | -0.84 | 0.41 |

The refit used the same boundary normalisation as the evaluation, radius free up to 0.8 and
it took the bound. That is the prediction confirmed: most of the gap between the thin object
and a random object was the fit optimising a different metric from the one being evaluated,
and refitting under the evaluation metric moves z from -5.01 to -0.84.

It is still negative. Random objects of the same family fit these letters at least as well as
the object does, and slightly better on average. On this construction the shadow hypothesis
is not supported: the object is not closer to the letters than its own family's random
members, and no per-letter match can be read as evidence for it.

The squiggle baseline is kept as a secondary row, labelled family-mismatched: letters sit
nearer thin random curves than to fat lobes, which is a statement about stroke thickness
rather than about the object.
