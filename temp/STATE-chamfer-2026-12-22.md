# Chamfer arm and descriptor arm, same design, committed 91-bank corpus

Run at 22 December 2026, 17:10 SAST. Corpus: `/workspace/repo/data/glyphs-font`, 91 banks,
7,215 glyphs, repo main `88c6caf`, not rebuilt, not changed. 7,117 glyphs enter the matrix
after the 98 general-category marks (Mn 84, Mc 14) are dropped, the same filter the
previous run used. Every number below is on that corpus at that commit.

## Two things settled before any accuracy was read

**The recovered within-family table is not the 91-bank corpus.** Its k column sums to 136
scripts; 91 banks hold 91 scripts, so the table was computed over the 154-bank pool the
expired sandbox built (91 committed plus 63 built by `build_ancient.py`, `build_rest.py`,
`build_cjk.py`). `seed_spread.py` and `analyze.py` glob `desc/*.npz`, which held all 154.
That pool is gone and `75708e4` was never pushed, so those numbers cannot be reproduced
from the repo. Both arms are therefore recomputed here on the committed 91, and no number
in this file should be read against the recovered table.

**The 7,117 against 7,215 loose end is closed.** Exactly 98 glyphs in the 91 banks are
general-category marks (Mn 84, Mc 14); 7,215 - 98 = 7,117. Both figures were right.
The manifests count glyphs, the descriptor matrix drops marks.

## Design, fixed before the run (both arms share it)

Per family, for each of seeds 0-9, each script with at least 8 glyphs contributes
`min(20, n)` glyphs drawn by `numpy.random.default_rng(seed).choice` without replacement.
Families need at least 3 such scripts. Identical glyphs, seeds and order for both arms.

- **descriptor**: 36 descriptors, standardised on the pooled balanced set, leave-one-out
  nearest centroid, balanced accuracy = mean of per-class recall. The previous run's method.
- **chamfer-NCM**: 128 px masks as the banks store them, 96 boundary points per glyph
  (`bench.points_of`), symmetric mean boundary distance, leave-one-out nearest class mean.
  This is the metric-space analogue of nearest centroid, so the arms share a decision rule.
- **chamfer-NN**: the same distances, leave-one-out nearest neighbour. Reported because it is
  the literal reading of the ask, and because it behaves differently.

Chamfer is not standardised: the builder already centres each glyph on its boundary mean and
scales to unit RMS radius in one window, so the masks are comparable as stored.

## Within family, 12 families, balanced accuracy over 10 seeds

| family | k | n | descriptor | chamfer-NCM | chamfer-NN |
| --- | --- | --- | --- | --- | --- |
| Semitic abjad | 3 | 60 | 0.787 (sd 0.033) | 0.668 (sd 0.050) | 0.762 |
| South Asian | 5 | 100 | 0.713 (sd 0.036) | 0.569 (sd 0.050) | 0.708 |
| Himalayan and Tibetan-derived | 5 | 100 | 0.688 (sd 0.038) | 0.328 (sd 0.030) | 0.662 |
| Levantine-Arabian | 3 | 60 | 0.618 (sd 0.050) | 0.445 (sd 0.052) | 0.510 |
| African | 5 | 100 | 0.582 (sd 0.046) | 0.339 (sd 0.042) | 0.507 |
| American | 3 | 60 | 0.553 (sd 0.063) | 0.370 (sd 0.049) | 0.547 |
| South Asian minority | 3 | 60 | 0.490 (sd 0.084) | 0.408 (sd 0.070) | 0.440 |
| Southeast Asian | 11 | 209 | 0.487 (sd 0.012) | 0.352 (sd 0.040) | 0.602 |
| Indic South | 5 | 100 | 0.434 (sd 0.046) | 0.375 (sd 0.059) | 0.507 |
| Aramaic-Iranian | 9 | 180 | 0.339 (sd 0.030) | 0.247 (sd 0.020) | 0.346 |
| Indic North | 20 | 400 | 0.311 (sd 0.013) | 0.218 (sd 0.020) | 0.350 |
| Greek and the West | 8 | 160 | 0.297 (sd 0.027) | 0.245 (sd 0.042) | 0.323 |

Mean over the 12 families: descriptor 0.525, chamfer-NCM 0.380, chamfer-NN 0.522.
Chamfer-NCM is below the descriptor arm in **12 of 12** families, mean difference -0.145 (sd 0.084).
Chamfer-NN is above the descriptor arm in 5 of 12, mean difference -0.003 (sd 0.059):
the two are level on average and the sign flips by family.

Eight families are skipped for having fewer than 3 scripts with a committed bank:
Aegean-Anatolian 1 (Cypriot), Cuneiform 1 (Ugaritic), North African 1 (Tifinagh),
Horn of Africa 1 (Ethiopic), European historic 1 (Elbasan), Caucasus 2, East Asian 2,
Constructed and notation 2. That is the real cost of the 91-bank corpus: the ancient
sign families the paper cares about are one script deep or absent, so "within family"
here is mostly modern scripts.

## Across families, 91 scripts pooled, 20 per script, 10 seeds, n=1,809

| arm | script level | family level |
| --- | --- | --- |
| chance | 0.011 | 0.220 (majority family) |
| descriptor | 0.181 (sd 0.007, 0.170-0.190) | 0.322 (sd 0.010, 0.305-0.334) |
| chamfer-NCM | 0.089 (sd 0.009, 0.073-0.106) | 0.171 (sd 0.011, 0.151-0.189) |
| chamfer-NN | 0.261 (sd 0.009, 0.241-0.275) | 0.413 (sd 0.009, 0.400-0.423) |

Chance at script level is 1/91 = 0.011. At family level the majority-family share is 0.220,
so the honest reference there is 0.220, not 1/20.

## What the Chamfer arm actually says

1. Raw pixel-space Chamfer between glyphs is nearly blind to script. On the balanced samples
   the mean within-script distance is only 1.05 to 1.08 times smaller than the mean
   between-script distance (African 1.068, Levantine 1.045, Indic South 1.082), and the
   class-mean distances differ by hundredths of a pixel.
2. Under the rule that matches the descriptor arm (nearest class mean), Chamfer loses in
   every family and across families: script 0.089 against 0.181, family 0.171 against 0.322.
3. Under nearest neighbour, Chamfer draws level with the descriptor arm on average, and the
   reason is visible: one glyph becomes a hub. The largest single predicted class holds up to
   0.50 of all predictions in a family (American 0.50, South Asian minority 0.48, Semitic
   abjad 0.45, Levantine 0.43), so the rule is partly measuring which glyph sits nearest the
   middle of the space rather than which script a glyph belongs to. A nearest-neighbour score
   that matches nearest centroid while its predictions concentrate on hubs is not the
   stronger result it looks like.
4. This is consistent with what the repo already says about the bench: the metric recovers
   stroke geometry and nothing else, and an arbitrary object scores 0.292 against random
   closed curves where chance is 0.037. Glyph-against-glyph Chamfer inherits that.
5. The deliverable asked for Chamfer within families and across families. It now exists, on
   the committed corpus, with the descriptor arm beside it on identical glyphs and seeds.
   What it does not do is rescue the comparison: on the space the paper reports, the 36
   descriptors carry more script signal than Chamfer does, at every family and pooled.

## Files and commands

```
python3 build_families.py     # families91.json: 91 banks, 0 unassigned, no family invented
python3 extract91.py 95       # desc91/, 91 banks, 7,117 glyphs, 20 ms per glyph
python3 chamfer_arm.py within # within_arms91.json, 30 s
python3 chamfer_arm.py across # across_arms91.jsonl, 41 s, resumable per seed
```

Families come from the repo's own committed taxonomy,
`temp/instinct-notes-2026-12-21/families-and-coverage.txt`, for ancient scripts, and from
`modern_families2.py`'s dict recovered verbatim from the 21 Dec transcript for modern ones.
The committed taxonomy wins where the two disagree: Cham, Javanese and Balinese sit in South
Asian, as that file has them, not in Southeast Asian. All 91 assignments are in
`families91.json` for checking line by line.
