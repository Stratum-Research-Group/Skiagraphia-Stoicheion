# Phoenician (22 letters), per-script audit

Status: first pass. The bench is a reimplementation, not the paper's code, so its numbers
are its own and are not the paper's.

## Scope

Phoenician, 22 letters, U+10900 to U+10915, rendered from Noto Sans Phoenician, one
typeface. Proto-Canaanite descendant, the ancestor of the Levantine lineage, so it sits at
the proto end of the descent chain and is the paper's primary set. One font only: the
typeface confound is not removed and no second typeface exists for this set in the
installed font set.

## What was run

Object family rebuilt from the paper's description: twisted tapered tube on a closed planar
Fourier core, K = 19 at m = 3, elliptical section aspect 0.38, tetrahedral frame, 27
Fibonacci orientations with roll fixed at zero, point light at 3.0 object diameters, screen
below, perspective, silhouette, 64 by 64 during fitting and 128 by 128 for scoring,
Hungarian one-to-one assignment, differential evolution popsize 4, 912 evaluations.

## Result

Top-1 identification 3 of 22, 0.136. Assigned distances 1.74 to 4.91.

Matched letters: U+10905 (waw), U+1090B (lamed), U+1090D (nun). All three keep rank 1
after the straight run is removed from their outline, and their distances move by 0.09 to
0.15. On this rebuilt bench they are not run matches: the match is not caused by the
segment the shadow covers.

The other 19 letters do not match, and their ranks run from 2 to 20.

## Controls

- Positive: a shadow used as a glyph matches its own orientation at distance 0.000, rank 1.
- Negative, random closed curves with matched ink fraction (0.117 against 0.109): top-1
  0.455, far above the 0.037 chance level. Consistent with the paper's null-calibration
  failure: arbitrary curves match this bench.
- Label shuffle: INVALID as implemented. Permuting the columns of the distance matrix and
  re-solving leaves the optimum unchanged, so the reported shuffle equals the real value by
  construction. It must be rebuilt as a random own-orientation assignment before it is
  quoted.

## What this does not establish

Nothing about shape. The bench measures stroke geometry. One typeface, one draw, a rebuilt
object family that is not the published object, and no per-letter seed spread.
