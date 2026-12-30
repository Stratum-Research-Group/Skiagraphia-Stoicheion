# Skiagraphia-Stoicheion

## Linear readouts of three-dimensional letterforms, and what they lose

Stratum Research Group, 2026

---

## Abstract

A three-dimensional form cast by a point light onto a plane produces a shadow. This
paper asks what survives when a letterform is read out that way: a letter is placed in
three dimensions, projected onto a screen, and the shadow is scored against a bank of
letterforms by a symmetric outline Chamfer distance under a one-to-one assignment.

The main result is a boundary, and it is negative in a specific way. The metric recovers
stroke geometry and nothing else. Across a sweep of 3,783 glyphs from 145 scripts, glyphs
whose outline carries a straight or gently curved run long enough for one shadow segment
to cover it are matched at 0.261 against 0.182 for the rest, a difference of 0.079 with a
permutation p below 1e-5 over 20,000 relabellings and a bootstrap interval of [0.052,
0.109]. The real pairing beats a scrambled assignment on 70.9 per cent of individual
glyphs, 0.183 against 0.240 over the sweep as a whole. Corner count, the first structural measure
tried, correlates -0.120 with the matched indicator, in the opposite direction, and does
not separate the glyphs at all.

Inside that boundary the bench is runnable, and its matched-budget comparison is real but
small. At 3000 evaluations the object's shadow scores a top-1 match of 0.426 averaged over
eight seeds (sd 0.100, range 0.318 to 0.636), against a matched null from the same family
fitted the
same way, which scores 0.359 over 28 draws (sd 0.086, range 0.227 to 0.500). The gap is
0.067, or 0.78 of the null's standard deviation, and a permutation test over 20,000
relabellings gives p = 0.046 one-sided; six of the 28 null draws, 21 per cent, reach or
exceed the object's mean. No script in the alphabetic sweep projects cleanly, and the
scripts most often proposed as special cases fail in the same way as the rest.

Because a low distance between two complex letterforms is as likely to be a coincidence
of ink as a shared form, and the score cannot tell the two apart, any argument that one
script descends from another cannot rest on this metric alone.

The object-side question is left open rather than answered. The bench as reconstructed here
has no discriminative power: a reconstruction of the object from the published description
does not separate from a null of its own family. The two pieces needed to test the claim
properly, the core curve's harmonics and the letter-to-orientation table, are
reconstructable by fitting rather than lost, and until they are fitted no measurement of
this object can
speak for the claim.

## 1. What this paper finds, and what it does not claim

The finding is a boundary, stated in the section that tests it and carried through the
rest of the paper. Under a symmetric outline Chamfer distance with a one-to-one
assignment, a shadow is matched to a letterform when the letterform's outline contains a
straight or gently curved run long enough for a single shadow segment to cover it, and it
is matched about 39 per cent more often than a letterform without such a run. That is
stroke geometry. It is not shape in the sense a reader of letterforms would use the word,
and the score reports a small number for a bar matched to a bar and for a zigzag matched
to a bar, with no way to tell the two apart from the number alone. The real pairing does
beat a scrambled one, on 70.9 per cent of individual glyphs, so the score carries
information; what it does not carry is shape.

The object-side result sits inside that boundary and is weaker than it first looked, and the
bench that produces it does not yet have the power to test the claim it was built for. A
reconstruction of the object from the published description does not separate from a null of
its own family, and the two pieces the test needs are missing from what is published: the
core curve's harmonics, and the letter-to-orientation table. Both are reconstructable by
fitting. Until they are fitted, the numbers below describe this reconstruction and not the
claim. The object's shadow is identified against a letter bank better than a matched null of
its own family, at p = 0.046 one-sided, by a margin of 0.78 of the null's standard deviation, and
a fifth of null draws beat the object's mean on their own. That is a real effect and a
small one. An earlier version of this work reported a single fit at the full budget as
the object's performance; section 5 says why that overstated the effect and shows the
seed spread that makes the difference.

It is a bench measurement of one operation: a linear projection of a three-dimensional
object, read out at a finite grid, scored by nearest match against a letter bank. It
reports what that operation preserves and what it destroys, with the numbers that show
where the boundary sits.

It is not a claim that any writing system was produced by this operation, nor that any
script carries a message of any kind. Nothing here depends on what any script is believed
to mean. The objects are geometric; the letter banks are shapes on a grid; the score
measures resemblance under projection. A reader who brings a further reading to these
results brings it himself.

Two things this paper cannot settle, and does not pretend to: the letterforms are taken
from pinned Unicode fonts rather than traced independently from cited plates, and the
correspondence between letters and positions is fitted per set rather than fixed in
advance. Both are stated again in section 9 as the real gaps, and the second is
reconstructable by fitting rather than lost.

## 2. The object and the operation

The object is a tube swept on a closed planar Fourier curve. The centre line is a curve in
the plane with m harmonics in x and y; the tube has a radius profile with a linear taper,
a twist about the centre line, and an elliptical cross-section whose aspect is a fixed
design constant, 0.38, rather than a fitted quantity. A tetrahedral frame carries the
scale, and a centroid in three axes places the object. The parameter count is K = 4m + 7,
which is 19 at m = 3, the primary setting.

The construction is a stand-in for the object described in the geometric-alphabet work of
Stan Tenen, which holds that the letters of a script are the shadows of one small
three-dimensional form seen at a fixed sequence of orientations. That work is named once,
here, as the source of the object's description, and nothing else in this paper depends on
it: no result is affected by its provenance, and the paper argues nothing about what the
claim means. The object is built from the description rather than from measured
parameters, and section 9 records what that costs.

The operation is a point projection. A light at a finite distance casts each surface point
along the ray through it to a screen plane; the shadow is the set of screen points hit.
The primary projection is perspective, with the light at 3.0 object diameters, and the
screen sits below the object with the shadow enlarged by the ratio of the two distances,
1.52x. An orthographic projection is also implemented and is not the primary. Shadows are
rendered in silhouette mode, the shadow of the solid body, at 64 by 64 during fitting and
128 by 128 for scoring, on a normalised coordinate window. Figure 5 shows the operation at
four orientations; figure 6 shows the object alone.

The 27 orientations are a fixed Fibonacci-sphere lattice of view directions with roll held
at zero. They are a pre-registered geometric grid, not a transcription of a published
letter-to-position table, and the difference is what section 9 is about.

The readout is a binary grid. The shadow is rasterised at 128 by 128 and scored by nearest
match, under a one-to-one assignment, against a bank of letterforms rendered at the same
resolution from a pinned font. The score is top-1: the fraction of letters whose own
shadow lands nearest their own glyph. Ties take fractional credit, because a collapsed
shadow set otherwise reports a perfect score.

## 3. Method

Sets are built from letter inventories, each set rendered to a bank of shadows at a fixed
resolution. Every glyph is one codepoint in a pinned typeface, hashed, and every set was
audited for duplicated rows, duplicated outlines and missing letters. The held-out
instance is a second typeface where one exists and a deterministic hand variant of the
same outline otherwise.

The object is fitted by a one-to-one assignment between its shadow positions and the bank,
using the Hungarian algorithm, at a stated evaluation budget. The assignment is one-to-one
because that is the form the claim asserts, and the constraint is not cosmetic: an
unconstrained per-letter argmin lets the optimiser collapse the shadow set, and the
collapsed object scored 0.773 on held-out Phoenician using 11 of the 27 positions. That
number is a property of the collapse, not of the object, and it is reported here only as
the reason the constraint exists. Fitting uses differential evolution with popsize 4.

Seeds are fixed per replicate index and never depend on the experimental level, so a
paired design stays paired. Every arm is reported with its seed count, its range and its
objective value, because a single fit at a fixed budget is one draw and not a measurement.

Each glyph and each projected shadow is centred on the mean of its boundary points and
scaled to unit root-mean-square radius. Only translation and scale are normalised; there is
no rotation, no mirror and no per-glyph deformation. A 30 degree rotation changes the
distance by 0.216 and a mirror by 0.149, against a self-distance of 0.000, so the metric is
sensitive to exactly the transformations the claim is about.

The distance is the symmetric boundary-to-boundary Chamfer distance, computed through
distance transforms rather than point-to-point search: for each pair, the mean distance
from one boundary to the other's field, in both directions, averaged. It is analytic,
fixed before the run, and has no learned component. Section 6.5 states what it can and
cannot do.

The null is the same pipeline with a different object. Where a null is described as
matched, it is drawn from the same parametric family, fitted at the same budget with the
same assignment rule, and scored on the same bank.

## 4. What the operation loses

A linear projection loses information exactly when two of the object's points differ by a
vector in the kernel of the map. For a finite readout there are two further losses that are
not projection losses at all: two points can remain distinct in the projection and still
fall inside one pixel of the grid, which we call bin collapse; and in a rendered view a
nearer surface can hide a farther one, which we call depth occlusion. Every failure
reported here is labelled with which of the three it is, because conflating them overstates
what the projection itself destroys.

## 5. The matched-budget result, and a correction

Table 1 gives both distributions at 3000 evaluations.

**Table 1.** Top-1 at a 3000-evaluation budget, object against matched null.

| arm | n | mean | sd | min | max | median | p95 |
|---|---|---|---|---|---|---|---|
| reconstructed object | 8 | 0.426 | 0.100 | 0.318 | 0.636 | - | - |
| matched null | 28 | 0.359 | 0.086 | 0.227 | 0.500 | 0.364 | 0.500 |

Gap 0.067, or 0.78 of the null sd; permutation p = 0.046 one-sided over 20,000
relabellings; 6 of 28 null draws, 21 per cent, reach or exceed the object mean.

**The correction.** An earlier pass of this work reported the object at 3000 as 0.636. That was a single seed,
and it is the highest of eight. The eight seeds give 0.318, 0.364, 0.364, 0.409, 0.409,
0.409, 0.500 and 0.636. Quoting the top of that spread as the object's performance
overstated the result in two ways: it hid the seed variation, and it made the object look
separated from the null when it is not. With the full seed set, the object's minimum sits
below the null's median, and a fifth of null draws individually match or beat the object's
average. The effect is real at p = 0.046 and it is small.

The same correction applies to the budget curve. At 900 evaluations the object scored
0.227, below the 900-budget null mean of 0.347 over 28 draws. The apparent jump from 0.227
to 0.636 across budgets was the difference between a poor seed at a small budget and the
best seed at a large one, not a property of the budget. What the curve actually shows is
that the objective and the endpoint are not monotonically related: the objective improves
steadily as the budget rises, 0.2325 at 0 evaluations, 0.1661 at 100, 0.1661 at 300,
0.1590 at 900, 0.157 at 3000, while the endpoint does not follow it. Optimising the
objective does not reliably improve the readout, and at some budgets it makes it worse.
That is a finding about the objective, not a limitation of the run.

## 6. What moves the score and what does not

### 6.1 Degrees of freedom, not shape

Holding the letter bank fixed and varying how many letters the fit is allowed to place
freely moves the score more than any shape manipulation we ran. With all 22 positions fixed
the score is 0.273 with 22 distinct orientations; with none fixed it is 0.636 with 12
distinct orientations. A score of 0.636 obtained by letting the fit collapse twelve of 22
positions onto one orientation is not evidence about shape. Every result in this paper that
could be affected by this is reported with its distinct-orientation count.

### 6.2 Inventory size

Scoring a fixed object against banks of different sizes, with the same object and the same
budget, gives 0.153 at n = 22, 0.128 at n = 24, 0.125 at n = 25, 0.121 at n = 26 and 0.111
at n = 27. The score falls as the bank grows, which is mechanical: a larger inventory
leaves less slack. Cross-set comparisons are therefore made at matched n, and the
matched-n spread is reported as its own finding rather than as a difference between
scripts.

### 6.3 Curvature

A paired manipulation of the object's curvature, with seeds that depend only on the
replicate index, gives mean top-1 of 0.330, 0.307, 0.330 and 0.261 across four curvature
levels, with a Friedman test at chi-square 2.818, p = 0.421. The manipulation did not move
the score. An earlier version of this test was unpaired, because its base and held-out
seeds were derived from the amplitude level; that run is withdrawn and is not used anywhere
in this paper.

### 6.4 Thinness

A paired manipulation of stroke thickness gives means of 0.250, 0.261, 0.284 and 0.261,
Friedman chi-square 0.088, p = 0.993, and a Spearman correlation between thinness and score
of rho = -0.046, p = 0.866. Thinness does not predict the score either. Phoenician alone
moves 0.455, 0.273, 0.182, 0.409 across the four levels, which is seed variation at four
draws per cell and not an effect.


### 6.5 What the shape metric can and cannot do

The score used throughout this paper is a symmetric Chamfer distance between outlines,
computed at a 128 by 128 readout, with a one-to-one assignment between letter positions
and letters. It is a distance on stroke geometry and nothing else. This section states
where it works, where it fails, and how to tell a true match from a low score, because
every other number in the paper is a count of what this metric did.

#### 6.5.1 The failure the figures show

When the best three matches per script are drawn as glyph against the shadow that
matched it (appendix contact sheets), a minority read as real matches: a bar matched to
a bar, a hook to a hook. The majority do not. Meroitic hieroglyph's zigzag is matched by
a plain vertical bar at a distance of 0.087, Samaritan's lined box by a fork at 0.125,
Manichaean's squiggle by a hook at 0.122. Those are not near misses. They are the metric
not seeing the thing, and the score cannot distinguish them from the true matches
because it reports a small number in both cases.

That observation is qualitative, and a paper cannot rest on it. The rest of this section
tests it.

#### 6.5.2 The structural measure that separates them

The property the eye is using when it calls bar-to-bar a match is whether the glyph's
outline contains a long run that a single straight shadow segment could cover. We
measure it directly: the longest run of outline points that stays within 2 per cent of
the glyph's span of a single straight chord, as a fraction of the outline. Call it the
cover fraction.

Across the full sweep, 3,783 glyphs from 145 scripts, one fit each at 900 evaluations,
splitting at the upper tercile of cover fraction:

**Table 6.5.1.** Matched rate by cover fraction, full sweep.

| band | glyphs | matched rate | real minus scrambled |
|---|---|---|---|
| high cover (top third) | 1,309 | 0.261 | +0.069 |
| rest | 2,474 | 0.182 | +0.050 |

difference 0.079; permutation p below 1e-5 (20,000 relabellings); bootstrap 95 per cent
interval [0.052, 0.109]; correlation of cover fraction with the matched indicator +0.129,
with the distance +0.023.

So a glyph whose outline contains a straight or gently curved run long enough to be
covered by one shadow segment matches about 39 per cent more often than one that does
not. The boundary the eye was drawing is real and it has a number.

#### 6.5.3 The control that would have killed it

If a scrambled assignment scored as well as the real one, the scores would carry no
information and the split above would be measuring noise. It does not. Over all 3,783
glyphs the real assignment gives 0.183 against 0.240 for a scrambled assignment, a gap
of 0.057, and the real pairing beats the shuffle on 70.9 per cent of individual glyphs.
Within the bands the gap is 0.069 on high-cover glyphs and 0.050 on the rest, so the
margin is larger where the structure is.

The metric therefore carries information everywhere and more of it on simple strokes. It
does not follow that complex glyphs carry none.

#### 6.5.4 A measure that does not work, reported as such

Our first structural measure was corner count, from turning angles above 35 degrees. It
does not work. Corner count correlates -0.120 with the matched indicator, in the
opposite direction to cover fraction, and a three-band split by corner count gave
matched rates of 0.21, 0.21 and 0.22, which is flat. On a 402-glyph pilot it also
produced no signal, and the straight-cover split on the same pilot gave 0.254 against
0.196 at p = 0.11. We report the corner measure because it was the first hypothesis, it
failed, and its failure is the reason the cover measure is the one we trust.

#### 6.5.5 Three things this result is not

First, the split was chosen after seeing the panels. It is a hypothesis that held, not a
pre-registered test, and the p-value should be read with that in mind. A replication on
held-out scripts would be needed to treat it as confirmatory.

Second, the effect is present in 88 of the 145 scripts, a majority but not a clean one.
That pattern says the effect belongs to glyph shapes that occur across many scripts
rather than to particular scripts, and it also says the per-script picture is uneven
enough that no single script's result should be read as an instance of it.

Third, the measure is a proxy for what a single shadow segment can cover, not a
simulation of it. A shadow is a curve; our chord is straight with a 2 per cent
tolerance. A gentle curve fits the chord only where it is nearly straight, so the
measure understates coverage for curved strokes and the true boundary may sit slightly
elsewhere.

#### 6.5.6 What this implies for the descent claim

The claim this paper can support is narrower than the one it started from. Outline
Chamfer distance recovers stroke geometry: a letterform whose outline has a long
straight or gently curved run will match a shadow with a comparable run, and will do so
more often than a letterform with structure. It does not recover shape in the sense a
reader would use the word. A low distance between two complex letterforms is as likely
to be a coincidence of ink distribution as a shared form, and the score offers no way to
tell the two apart.

Any argument that a set of scripts descends from a common source cannot rest on this
metric alone. It can rest on it where the letterforms are simple strokes, and it must be
argued some other way where they are not.

### 6.6 Null decomposition

Decomposing the null into a fitted null, a permuted null and a foreign-object null gives
0.369, 0.046 and 0.142 respectively over eight draws, with Wilcoxon p = 0.0078 for both
comparisons. The fitted null scores high because fitting is powerful, not because the
object is special; the permuted and foreign nulls show how much of the score is shape at
all.

### 6.7 The glyphs read directly: a descriptor space and its renderer control

Every result above reads a letter through the projection. This section removes the
projection and asks whether scripts share form when the glyph itself is described, and
whether the answer survives a change of renderer. The readout is 36 shape descriptors per
glyph in six families: corner count at two thresholds and corner density, a seven-bin
curvature histogram from the turning angles of the outline, a five-bin stroke-width
distribution from the distance transform, aspect ratio with two ink-fill ratios, five
skeleton statistics from a thinned mask, and the seven Hu moments. Every glyph in every
pool is first put in the frame the paper states in section 3, centred on the mean of its
boundary points and scaled to unit root-mean-square boundary radius on the same 128 grid,
so the descriptors are computed on masks that mean the same thing.

Three pools are described. The recovered bank is five scripts and 121 letters. The font
pool is 91 scripts and 7,215 letters rendered from the pinned Noto faces by the committed
renderer, R1. The third pool is the same 7,215 letters through a second renderer, R2, which
draws each glyph at the target scale with hinting on and no supersampling, so its masks are
aliased and its outlines hinted where R1 draws at 1024 and resamples bilinearly. R1 is the
committed builder's own code path. It reproduces the committed bank glyph for glyph on the
one script checked exhaustively (Runic, six of six at IoU 1.000) but agrees at a mean IoU of
0.956 over a 300-glyph sample across twelve scripts, so the committed banks carry a
rasterisation difference from their own builder that this work did not track down. The
renderer contrast below is therefore between two rasterisations of the same faces, and it
should be read as a lower bound on how much a renderer can move these numbers.

**Table 6.7.1.** Script separation in the descriptor space, by pool.

| pool | scripts | letters | silhouette | LOO balanced accuracy | permutation null | z |
|---|---|---|---|---|---|---|
| recovered bank, R1 | 5 | 121 | 0.001 | 0.546 | 0.195 | 7.7 |
| font pool, R1 | 91 | 7,215 | -0.209 | 0.184 | 0.012 | 74.9 |
| font pool, R2 | 91 | 7,215 | -0.202 | 0.177 | 0.011 | 66.9 |

Leave-one-out nearest-centroid balanced accuracy is the fraction of glyphs whose script is
recovered with the glyph itself excluded from its own class centroid; the null is the same
statistic over 200 relabellings, and z is the observed value against that null. In every
pool the script label is recoverable far above chance. In none of them does it form
clusters. The silhouette is 0.001 across five scripts and -0.209 across 91, and figure 7a
shows the five-script space directly: Runic occupies one flank, Nabataean the other, and
Palmyrene, Phoenician and Samaritan interpenetrate in between. The first three components
carry 0.264, 0.153 and 0.120 of the variance and 13 components are needed for 90 per cent,
so there is no small set of axes on which the scripts separate.

The separation statistic is not a renderer artefact. Describing the same 7,215 letters
through R2 moves the balanced accuracy from 0.184 to 0.177 and the silhouette from -0.209
to -0.202, and the same letter is still found across the two renderers 75.1 per cent of the
time against a chance of 0.07 per cent, with the same script found 81.4 per cent of the
time against 1.0 per cent. Figure 7b draws 400 of those pairs: the two renderings of a
letter sit close together relative to the spread of the pool, joined by short segments.

That is the control, and it is a weaker control than it looks, for two reasons the numbers
give directly. First, a renderer change moves a script's centroid. Under a shared
standardisation the mean shift of the 91 script centroids between R1 and R2 is 0.868
against a mean distance to the nearest other script of 1.597, so a rasterisation change
alone moves a script 61 per cent of the way to its nearest neighbour, and for the worst
script 2.2 times past it. Second, the descriptor families that separate scripts best are
the ones that move most when the renderer changes. Reading a letter across R1 and R2, the
identification rate is 0.617 from aspect ratio and the ink-fill ratios, 0.405 from the Hu
moments, 0.336 from stroke width, 0.150 from the skeleton, 0.055 from curvature and 0.013
from the corner counts, against 0.721 for all 36 together. Corner count and curvature are
among the families that carry the separation in table 6.7.1, and they are the families a
renderer change destroys. Corner count, it should be said, is the measure that failed as a
predictor of the Chamfer match in section 6.5.4; its usefulness here is specific to this
space and does not transfer back.

One thing this settles. The recovered bank is not a second typeface. Rendering the five
shared scripts from the pinned Noto faces and comparing letter for letter against the
committed recovered masks gives a mean IoU of 0.944 after the paper's normalisation
(Nabataean 0.949, Palmyrene 0.936, Phoenician 0.942, Runic 0.952, Samaritan 0.940, 121
letters). The recovered bank is the same Noto outlines through a slightly different
rasterisation. So the comparison between the two banks is a cross-renderer comparison, not
a cross-typeface one, and it cannot be made a cross-typeface one: one typeface covers those
five scripts.

The renderer behind the recovered bank is not recoverable. It is not in the tree and not in
any commit; the only font code in the repository is `data/build_font_bank.py`, added after
the bank existed. Searching the rasterisation family against the 121 recovered masks does
not beat the committed recipe: the window half-width of 2.2 is a sharp optimum, with 2.1
giving 0.867 and 2.3 giving 0.800 agreement, full-connectivity boundaries beat
cross-connectivity everywhere, and no draw size, supersample factor, threshold, centring
rule or resampling order improves on it. The 5.6 per cent residual is glyph-level, which is
to say a font build or a hinting difference, not a different renderer design. R2 is
therefore a deliberately different rasterisation rather than the original one, and the
control it supplies is a lower bound on how much a renderer can move these numbers.

#### 6.7.1 What this is not

First, these are descriptive statistics of a space whose descriptor list was chosen after
looking at the glyphs, not a pre-registered test. The balanced accuracy says the script
label is recoverable; it does not say which descriptor families would have been chosen
blind, and it does not license a ranking of scripts by separability, because with a
negative silhouette in the 91-script pool that ranking is mostly a statement about class
sizes and centroids.

Second, no cluster structure appears at any pool size, so nothing here says a script is a
natural kind in this space. A high identification rate with a negative silhouette is a
statement about class centroids being distinguishable, not about the glyphs of a script
occupying a region of their own.

Third, the two-renderer control covers one alternative rasterisation, not the recovered
one, and the shift of 61 per cent of the nearest-script distance says the residual renderer
sensitivity is large enough that a descriptor-space claim about scripts should be quoted
with the renderer it was measured on. That is the same trade section 6.5 makes for the
Chamfer score, arrived at from the other side: the structural families are where the signal
is and also where the fragility is.

#### 6.7.2 Re-derived descriptor arm on the 137-bank corpus

The original 36-descriptor implementation behind table 6.7.1 lived in an expired sandbox and
is not in the repository, so it cannot be extended to the 46 added ancient-script banks or
reproduced directly. Rather than leaving that arm on 91 banks beside a 137-bank Chamfer arm,
the descriptor arm is re-baselined here with the committed re-derived implementation
(`data/ancient-banks/descriptors.py`, run via `data/ancient-banks/run_desc.py`, results in
`data/ancient-banks/desc_arms.json`). Both the 31-script baseline ("before") and the
51-script ancient-script corpus ("after") are evaluated by the same code path so the
before/after delta is valid; the absolute values are not the unrecoverable ones from the
earlier sandbox.

| family | before (31-script subset, re-derived) | after (51-script, 137-bank corpus) |
| --- | ---: | ---: |
| Egyptian-Meroitic | — (new) | 0.793 (k=3, n=60) |
| Cuneiform | — (new) | 0.785 (k=3, n=60) |
| South Asian | 0.700 (k=5, n=100) | 0.700 (k=5, n=100) |
| Aegean-Anatolian | — (new) | 0.534 (k=5, n=100) |
| Levantine-Arabian | 0.627 (k=3, n=60) | 0.467 (k=5, n=100) |
| Greek and the West | 0.316 (k=8, n=160) | 0.220 (k=12, n=240) |
| Aramaic-Iranian | 0.293 (k=9, n=180) | 0.205 (k=14, n=279) |

Across families on the same re-derived code: before, 31 scripts (`n=620`), script balanced
accuracy 0.237 (chance 0.032), family 0.386 (majority baseline 0.290); after, 51 scripts
(`n=1,019`), script 0.216 (chance 0.020), family 0.385 (majority baseline 0.274). The
companion Chamfer arm (`data/ancient-banks/within_chamfer_ancient.json`,
`data/ancient-banks/across_chamfer_ancient.json`) and eight pre-registered script pairs
(`data/ancient-banks/pairs.json`) sit on the same 137-bank corpus.

## 7. The alphabetic sweep

Every script with an inventory of at least eight letters and font coverage is scored under
the same pipeline. Of 153 letter-bearing groups enumerated, 114 are alphabetic or abjad,
and 106 have at least eight letters covered by a pinned font. No script projects cleanly.
Ogham scores at chance, 0.038, and the high scorers are modest: Runic 0.370, Gothic 0.333,
Avestan 0.333, Glagolitic 0.259, Armenian 0.222, Brahmi 0.222, Coptic 0.222. Hebrew sits
near the bottom of the group, 0.148 at 27 letters and 0.136 with the five final forms
stripped to 22, failing in the same way the majority of scripts fail; Old South Arabian is
lower at 0.111. Each of these is a single draw per script, and the per-script seed spread
is the next thing to run before any between-script claim is made. Figure 3 shows the eight
sets scored at a common N of 22, where no set has slack in the assignment, and the spread
across them, 0.591 at the top and 0.136 at the bottom, is the size of the between-set
variance that no measurement here predicts.

The boundary sweep in section 6.5 is a separate run, with its own script count of 145 and
its own glyph count of 3,783. Its numbers are not pooled with the 106-script sweep here.

The full repertoire is larger than the sweep. A census from the Unicode character database
finds 283,440 assigned codepoints, of which 143,679 carry a glyph under our in-out rule,
and 139,761 are excluded as control, format, surrogate, private-use, unassigned or
separator characters. Scripts with no Unicode encoding at all, among them Indus,
Rongorongo, Voynich and proto-Elamite, cannot enter the sweep, and the coverage claim is
limited to what is encoded. (Linear A is encoded in Unicode, U+10600 to U+10767, 341 signs;
it was listed here in error in an earlier draft.)

Cost of the full repertoire at the fit pipeline: 3.4 seconds per glyph per draw, so 489,000
seconds, or 5.7 days of one core for a single draw over all 143,679 glyphs. A reduced-grid
run comes first, with its resolution sensitivity measured, and the full-resolution run is
left to the person with the machine time.

## 8. The bench's own gates, and what they cost

The gate that decides whether a bench of this kind is measuring anything is null
calibration: random objects against random curves must score at chance, or the pipeline is
reading something other than the object. That gate failed. At the 900-evaluation budget,
random objects scored 0.292 against the random-curve set, against a chance of 0.037, and
0.347 against Phoenician. A bench on which an arbitrary tube identifies held-out glyphs at
eight times chance is not measuring letterforms; it is measuring a shape statistic that
letters share with random closed curves. Everything else in this paper is downstream of
that failure, and it is the reason the boundary in section 6.5, rather than the
identification score, is the paper's result.

The power gate failed as well. At the pre-registered effect size, seven of twenty-two
correct, the simulated power of the pre-registered rule is 0.58 at N = 22 and 0.56 at
N = 44. A design that cannot detect its own minimum effect at its own sample size cannot
return a positive result, and a negative from it is weak evidence.

The optimiser gate is only partly met. Fitting the object to its own projections recovers
the generating objective, 0.1565 against 0.1570, but recovers the generating
correspondence only 44 per cent of the time, because many orientations of this family
produce similar silhouettes. The shadow set is not identifiable from shape alone, which
caps what any downstream accuracy can mean.

Two methodological findings are worth separating from the claim. First, the
letter-to-position assignment must be one-to-one, for the reason given in section 3: with
independent per-letter argmin the optimiser collapses the shadow set and the bench reports
a high score that is a property of the collapse. Any implementation that omits the
constraint will report a positive. Second, N scored is the strongest single correlate of
the score across sets, rho = -0.56 at p = 0.025, and it is mechanical: a 27-letter script
fills every position with no slack, while a 21-letter script leaves six spare positions to
absorb a wrong assignment. Any cross-set comparison in a 27-position design carries that
confound, and the matched-N analysis of section 7 is the version that does not.

## 9. What this does not establish

First, the letterforms are glyphs rendered from pinned Unicode fonts, not tracings made
independently from cited plates by two people. A font's letterform is one designer's
decision, so every score here is conditional on typeface choice. Plate-traced
vectorisation is the next step and it is not done.

Second, the correspondence between letters and positions is fitted per set, not fixed in
advance. The 27 orientations are a geometric grid, and the letter-to-position map is
fitted for each set at a cost of log2(27) = 4.75 bits per letter, 104.6 bits for 22
letters. The published letter-to-position table was not recovered for this build, so the
stricter test, in which the correspondence is fixed in advance and costs nothing, was not
run. That table is reconstructable by fitting rather than lost, and it is the first thing
to fit before the correspondence can be treated as fixed.

Third, the readout resolution. Everything reported is at 128 by 128. Scoring at 512 is
queued and not run. Until it is, the resolution gap is unresolved pending a
full-resolution run, not a limitation accepted by choice.

Fourth, one fold. The split is a single fold, so the claim replicates on held-out letters
within that split only. A third fold and a second disjoint split are queued.

Fifth, single draws. The alphabetic sweep is one draw per script, and between-script
orderings are not established until per-script seed spreads exist.

Sixth, and it governs everything above it: the bench as reconstructed has no discriminative
power. A reconstruction of the object built from the published description, with the same
parameter count, the same 27 orientations and the same normalisation, does not separate from
a null drawn from its own family. Scored against 150 random objects of the same family, its
assigned shadows give a mean z of -0.90 for the hand-built object and -1.09 for a refit
against the same measure, and the sign holds under a paired null that draws one shadow per
comparison and under a turning-function measure that removes thickness and ink mass. Those
numbers belong to the reconstruction, not to the paper's runs. What they establish is that
the object cannot be rebuilt from the published description alone: the core curve's harmonic
content is missing, and it is reconstructable by fitting.

## 10. What would make this useful to someone building a script

The findings above describe failures. The constructive form of the same result is a
constraint: a set of letterforms is projectable under a linear readout when their
difference set is spread over the sphere, so that no sampled orientation annihilates a
difference vector. Grid-aligned and symmetric forms, built from horizontal and vertical
strokes, should have few good orientations; diagonal-heavy and curved forms should have
many. That prediction is stated here and will be tested per glyph and per script, and then
used to generate an alphabet which must score as fully projectable at every sampled
orientation. If the generated alphabet fails that gate, the rule is wrong or incomplete,
and the paper will say which.

## 11. Figures

![Figure 1](figures/fig1-shadows-27-orientations.png)

**Figure 1.** The reconstructed object's 27 projections, perspective, silhouette mode, at
the fixed Fibonacci-sphere orientations with roll held at zero. The forms are fat solid
lobes and resemble one another; this is the shadow set the bench scores.

![Figure 2](figures/fig2-shadows-object-vs-random.png)

**Figure 2.** Six orientations of the reconstructed object (top) against the same six of a
random object of the same family that scored higher (bottom), held-out Phoenician, one
draw each at the 900-evaluation budget: 0.227 for the object, 0.682 for the random tube.
The random tube's forms are thin, spindly and multi-limbed, and visibly more distinct from
one another. The obvious reading, that the metric rewards the least solid shadow, is
refuted by the paired thinness manipulation in section 6.4.

![Figure 3](figures/fig3-scripts-matched-n.png)

**Figure 3.** Eight scripts at N = 22 on a common scale, with each set's held-out top-1 at
the left, one draw per set: Samaritan 0.591, Nabataean 0.455, Syriac 0.409, Mandaic 0.409,
Imperial Aramaic 0.364, Phoenician 0.227, Palmyrene 0.227, Hebrew with the final forms
stripped 0.136.

![Figure 4](figures/fig4-phoenician-matches.png)

**Figure 4.** Phoenician held-out glyphs against the shadow assigned to each letter, the
four best ranks (all rank 1) above and four of the worst below (ranks 5, 8, 14 and 19).
The rank-1 matches are not matches: an angular four-stroke letter is awarded a small
crescent, a taw a fat crescent. These are the least bad of 27, and the figure is the
reason section 6.5 treats the score as a stroke-geometry measure rather than a shape
measure.

![Figure 5](figures/fig5-projection-operation.png)

**Figure 5.** The projection as an operation, four orientations, isometric view. The light
is at 3.0 object diameters, the screen sits below the object with a visible gap, and the
silhouette is drawn where the rays land, enlarged by the ratio of the two distances,
1.52x. The scene camera is orthographic for legibility; the projection drawn inside each
panel is perspective.

![Figure 6](figures/fig6-object.png)

**Figure 6.** The reconstructed object: a twisted, tapered tube on a planar Fourier core
curve with m = 3, inside the tetrahedral frame, K = 19 parameters in total. Blue is the
core curve, grey the tube surface, gold the frame.

![Figure 7](figures/fig7-descriptor-pca.png)

**Figure 7.** The descriptor space. (a) The five recovered scripts, 121 letters, on the
first two principal components of 36 shape descriptors: 26.4 and 15.3 per cent of the
variance, with a silhouette of 0.001, so the scripts are distinguishable by centroid and do
not occupy separate regions. (b) The same 400 letters of the font pool described through two
renderers, open circles R1 and crosses R2, joined where the pair is the same letter. The
segments are short relative to the spread of the pool, which is what the renderer control in
section 6.7 measures: 75.1 per cent of letters keep their identity across the two.

The per-script contact sheets referred to in section 6.5.1 are the same construction as
figure 4 extended to the best three matches for each of the 145 scripts in the boundary
sweep. They are not reproduced here; the counts taken from them are the numbers reported
in section 6.5.

## 12. Availability

This repository holds the paper, the figures and the claims register. It does not hold the
scoring scripts or the run outputs: the claims register names, for every number in the
paper, the run file that produced it, and those files live in the project archive rather
than here. Section 3 states the method in enough detail to reimplement, and section 6.5
states the measure precisely enough to reimplement that.

## 13. Licence

Three kinds of material sit in this repository, and each carries the licence its own
rights holder has granted. Being included here relicenses nothing.

**Code.** The scripts and build files, including everything under `data/` and `working/`,
are released under the Apache License 2.0. The full text is in `LICENSE`.

**Paper text and our own figures.** `paper.md`, `claims.md` and the figures in `figures/`
that this work produced are released under Creative Commons Attribution 4.0 International
(CC BY 4.0). Attribute them to Stratum Research Group, Skiagraphia-Stoicheion, 2026.

**Images from an archive.** An image taken from an external archive keeps that archive's
licence. It is reproduced here under that licence, credited in place, and neither licence
above covers it: our CC BY 4.0 does not extend to the image, and the image's licence does
not extend to the rest of the paper. Every such figure carries a credit block in its
caption and a row in `figures/CREDITS.md`.

*Swedish Rock Art Research Archives (SHFA).* Source images are treated as CC BY-SA 4.0.
The licence is read from the image's own IIIF manifest rather than from the archive's about
page (which currently states CC BY 4.0); where the two disagree the manifest governs, and
the stricter share-alike term is used pending direct verification of a manifest. A figure
that reproduces or derives from an SHFA image names the photographer (the record's
Upphovsperson), the institution, the year (where present) and the image ID, gives the
IIIF manifest URL (`https://shfa.dh.gu.se/api/iiif/manifest/<image id>/`), and states
CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/). Any redrawing, tracing or
annotation of an SHFA image carries the share-alike term and is released under CC BY-SA 4.0.
SHFA asks to be told at shfa@gu.se, with a link to the published work, when images from the
database are published.

*Himalayan Rock Art Database (HiRADa, Nakala).* HiRADa items are published under
CC BY-NC 4.0, which withholds the commercial reuse that this paper's CC BY 4.0 grants.
No HiRADa image is reproduced in this paper, in its figures, or anywhere in this
repository. HiRADa contributes derived statistics only: counts and rates computed from
the database, reported as numbers and cited to the item DOIs they rest on. No CC BY-NC
4.0 material appears in this work.

A figure with no credit block in its caption is ours, and is CC BY 4.0.

### 13.2 What this section does not settle

The letter figures in `temp/` and `working/` that the glyph bank is built from, and the font
pool behind them, are third-party material: their own terms govern and are not restated here.

None of the figures currently in `figures/` derives from either archive; all seven are our own
renders. No caption in section 11 carries a credit block today, and the SHFA block applies to
the first figure that needs one.
