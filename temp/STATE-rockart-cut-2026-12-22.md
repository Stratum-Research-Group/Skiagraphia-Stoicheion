# Rock-art convention cut: pre-registered statistic, fitted, and stopped

Run at 22 December 2026, 17:00 SAST. Corpus named throughout: SHFA (shfa.dh.gu.se),
CC BY-SA 4.0, Tracing (Plastic) = type id 944, 2,117 images at 1,000 px. Repo read at
Skiagraphia-Stoicheion main 88c6caf.

## What this run did

Re-harvested the SHFA corpus from scratch, because the 09:07-09:15 images were lost with
the sandbox. Every number below is from this run, not carried over.

1. Gallery harvest, pages 1-1077 of /api/gallery/.
   `python3 harvest_chunk.py 1 280`, `281 720`, `721 1077` (6 concurrent, 50 ms spacing)
   26,915 records, 26,915 unique ids, matching /api/type_categorized/ (All images 26,915).
   Type counts: Photo 13,051; Slide 3,474; Rubbing 2,189; Tracing (Plastic) 2,117;
   Drawing 1,298; other 4,786.
   Tracings: 2,117, over 1,795 distinct sites and 648 distinct rock_carving_objects.
   Largest site 136768 with 22 tracings (1.0 per cent of the corpus).
   Year field: 2,085 integer years, 37 distinct, 1932-2020, and 32 nulls. (The 09:07 report
   said 38 distinct years; the difference is the null bucket or a counting difference, and
   I have not chased it further.)

2. Image download, all 2,117 at 1,000 px through IIIF.
   `python3 dl.py 0 700`, `600 1200`, `1200 1700`, `1700 2117`
   2,117 files, 0 failures, 117 MB. Every record's attribution string is in tracings.json
   (rights: CC BY-SA 4.0, requiredStatement stored).

3. Per-image statistics, all 2,117, one pass.
   `python3 imgstats.py 700`, `800`, `800` (resumable, appends imgstats.jsonl)
   Colour rules as in the 09:15 run (red: r>0.35, r>g+0.18, r>b+0.18, s>0.35; black:
   max<0.42, s<0.55). Accepted red components: area >= 40 px, h,w >= 8 px.
   Result: 844 images have no accepted red component, exactly the 844 "black only" the
   09:15 run reported, so that split reproduces.
   Calibration half (site id even): 1,060 images, 640 with red, 4,594 red components.
   Scoring half (site id odd): 1,057 images, 633 with red, 424 with no red.
   Calibration-half component quantiles: stroke thickness 2.0 / 2.08 / 2.5 / 3.95 / 6.92 px
   (5/25/50/75/95); bbox diagonal 15.6 / 31.3 / 68 / 186.6 / 731 px.

4. Pre-registration, written before any scoring.
   File: rockart/convention_cut_v2.json
   sha256 3bc0a82c78a9ee2f731ed38b777d85578fae71775df137b20a9e4203af0413ad
   `python3 fit_cut.py` (fits on the calibration half only; no rate is computed in it)
   Statistic: per red component, log10 stroke thickness T = 2*area/perimeter (perimeter =
   boundary pixels of the component mask, 4-connected erosion) and log10 bbox diagonal
   D = sqrt(h^2+w^2). This is the replacement statistic the 09:15 report proposed.
   Model: 2-component full-covariance Gaussian mixture on (log10 T, log10 D), EM, 800
   iterations, deterministic initialisation at the 25th and 75th percentiles, half the
   marginal variances, equal weights.
   Decision: a component is annotation-like iff posterior(annotation) >= 0.5, where the
   annotation component is the one with the larger mean log10 D. An image is
   red-as-annotation iff at least half its accepted red components are annotation-like,
   red-as-glyph otherwise, black-only when it has none.
   Stop conditions, written into the file before fitting: a component weight below 0.02;
   more than 95 per cent of calibration components in one class; or the annotation
   component not being the thinner one.

## What came back, and why this stage stops here

The mixture fitted cleanly and separated on scale:
  means (log10 thickness, log10 diag) = (0.406, 1.553) and (0.568, 2.369)
  i.e. 2.5 px thick at 36 px across, against 3.7 px thick at 234 px across
  weights 0.559 / 0.441; 2,646 components glyph-side, 1,948 annotation-side at
  posterior 0.5, so no degenerate single class and no tiny component.

But the component with the larger bounding box is the THICKER one, not the thinner one.
The 09:15 hypothesis was that exfoliation hairlines are large and thin while glyph
contours are small and thin, so scale plus thickness would separate them. On the
calibration half the large components are 3.7 px thick against 2.5 px for the small ones.
The third pre-stated stop condition therefore fired: "annotation component is not the
thinner one". By the brief's own rule - report a group table only if the statistic
supports one - this statistic does not support one, and nothing was scored.

The fitted file records stopped: ["annotation component is not the thinner one"].

## The check that settles it (run after the cut was frozen, before any rate)

Applied the frozen rule unchanged to the six 2020 Lommeland tracings, where the 09:07
report established by eye that the red hairlines are labelled exfoliation and are not
glyphs at all. Under the frozen rule five of the six come out red-as-glyph:
  137035 Lommeland 51:1  7 components, annotation share 0.00 -> red as glyph
  137036 Lommeland 52:1  0 components                      -> black only
  137037 Lommeland 54:1 31 components, share 0.19          -> red as glyph
  137038 Lommeland 56:1  7 components, share 0.43          -> red as glyph
  137039 Lommeland 57:1  1 component,  share 0.00          -> red as glyph
  137040 Lommeland 59:1  4 components, share 1.00          -> red as annotation
So the statistic does not recover the one convention difference that is known independently
for these panels. A group table built on it would be a scale table wearing a convention
label, which is the failure the earlier run already caught once with density.

## State of the rock-art track after this run

Done and reproducible from this repo's temp notes: corpus harvest, download, per-image
statistics, and a pre-registered statistic fitted on the calibration half with a recorded
hash. Two pre-registered statistics have now failed on this corpus, density in the 09:15
run and thickness-plus-scale here, and the second failed a direct check against known
panels rather than only failing its own stopping rule.

Not done, and not faked: no G0, no motif rate, no group table. The scoring half has been
read only for the counts above (images, images with red), never for a rate.

What would move it, in the order I would try:
1. Treat convention as a known covariate, not a measured one. Stratify by documentation
   series (institution plus author plus year), hand-verify a sample of panels per series
   by eye, and report per-series rates with the series sizes. That is a labelling job of a
   few hours, not a threshold-fitting job, and it does not pretend the image carries the
   label.
2. If an image-derived statistic is still wanted, use the black ink, not the red. In the
   Foss 2011 convention the figures are red outlines with black cup marks; in Lommeland
   2020 the figures are solid black. Black is the one channel that is figures in both.
3. G0 is the right first gate either way: repeat tracings of the same rock_carving_object,
   648 objects, and only the four groups with at least 30 repeat-documented objects can
   carry a rate. That has not changed.

## Commands, in order

  mkdir -p work/ancient/rockart/img
  python3 harvest_chunk.py 1 280        # 7,000 records, 55 s
  python3 harvest_chunk.py 281 720      # 11,000 records, 86 s
  python3 harvest_chunk.py 721 1077     # 8,915 records, 71 s
  python3 dl.py 0 700 / 600 1200 / 1200 1700 / 1700 2117      # 2,117 images, 0 failures
  python3 imgstats.py 700 / 800 / 800   # 2,117 records, imgstats.jsonl
  python3 fit_cut.py                    # pre-registration + cut, calibration half only
  python3 check_named.py                # post-freeze diagnostic, 6 known panels
