# The measure, diagnosed before any further sets

Phoenician, rebuilt bench, 22 letters, 27 shadows.

## The shadow set is not degenerate

Mean pairwise chamfer among the 27 shadows 6.69, median 6.14, minimum 1.05, maximum 15.03.
Nearest-neighbour distance among shadows median 2.71, maximum 3.83. No shadow is within ten
per cent of another. So the 27 shadows are distinct shapes, not near-duplicates, and the
"small set of coarse blobs" explanation for the squiggle result does not hold in that form.

## The shadows are farther from the letters than random squiggles are

Normalising both glyphs and shadows on their boundary points, so the comparison is shape
against shape rather than ink mass against ink mass, and scoring each glyph against 200
random closed curves:

- mean z-score of the assigned shadow against the squiggle distribution: -2.86
- fraction of glyphs whose own shadow is closer than the squiggle mean: 0.18

Negative z means the assigned shadow is farther from the glyph than a random squiggle is.
Every letter in this set is closer to a random closed curve than to the shadow the bench
assigned it. That is the root cause of the squiggle result, and it is not a ranking artifact:
it is the geometry.

## What that does to the per-set numbers

With boundary normalisation on both sides, top-1 for Phoenician is 0.136 and 22 of the 27
shadows are used, so the assignment is not collapsing onto a few shapes. The score is low
because the shadows are far away, not because the assignment is degenerate.

## What follows

No per-set top-1 from this bench can be read as a match until the shadow set sits closer to
the letters than the squiggle baseline does. The two candidate causes, in order of
likelihood: the object family as rebuilt here does not produce letter-like silhouettes at
all, or the rasterisation and normalisation of the silhouette differs from the paper's. Both
are testable: the first by checking the object against its own projections and against the
figure-1 shape family from the paper, the second by matching the paper's stated procedure
exactly, 64 by 64 during fitting, silhouette of the solid, unit RMS on the boundary.

Until one of them is resolved, the block-versus-curve question is not askable, and no set
goes into temp/ on the old measure.
