# Skiagraphia-Stoicheion

A computational test of a projection claim about letterforms.

The claim under test is that a single three-dimensional object, viewed from many positions
between a light and a screen, casts the two-dimensional shadows that are the letters of an
alphabet. This repository turns that into a falsifiable experiment rather than an assessment
of it.

## What is tested

Glyph outlines are compared against projected silhouettes of a parameterised object family by
an outline Chamfer distance, with the alignment procedure fixed in advance. The object is
fitted on part of each alphabet and scored on the held-out rest, so a fit cannot be obtained
by giving every glyph its own projection. The same metric is then run on control sets the
claim does not cover: Latin, Cyrillic, and random closed curves matched for stroke statistics.

## What was found

The metric recovers stroke geometry and nothing else.

Across 3,783 glyphs from 145 scripts, one fit each, splitting at the upper tercile of cover
fraction:

| group | glyphs | matched rate |
| --- | --- | --- |
| high cover (outline carries a straight run one shadow segment can span) | 1,309 | 0.261 |
| rest | 2,474 | 0.182 |

Difference 0.079, permutation p below 1e-5 over 20,000 relabellings, bootstrap 95 per cent
interval 0.052 to 0.109. A glyph whose outline contains a straight or gently curved run long
enough to be covered by one shadow segment matches about 39 per cent more often than one that
does not.

The real assignment beats a scrambled one everywhere: 0.183 against 0.240, winning on 70.9
per cent of individual glyphs.

Corner count, the first proxy tried, correlates -0.120 with the matched indicator and its
three-band split is flat at 0.21, 0.21 and 0.22. It is the wrong measure and is reported as
the wrong measure.

## What this does not establish

The metric recovers stroke geometry, not shape in the sense a reader would use the word. A low
distance between two complex letterforms is as likely to be a coincidence of ink distribution
as a shared form, and the score offers no way to tell the two apart.

Any argument that a set of scripts descends from a common source cannot rest on this metric
alone.

The split above was chosen after seeing the panels, so it is a hypothesis that held rather than
a pre-registered test. The effect is present in 88 of the 145 scripts, a majority but not a
clean one, which says it belongs to glyph shapes rather than to scripts.

## Status

The paper is being finalised; its sections and figures follow in this repository.
