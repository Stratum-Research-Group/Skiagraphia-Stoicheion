# Samaritan (22 letters)

Produced by the general pipeline (`bench/pipeline.py`). One typeface unless stated; the typeface confound is not removed.

## Result

Top-1 identification 7 of 22, 0.318. Label shuffle mean 0.035, 95th percentile 0.091.

Set descriptor PCA: first three components 0.370, 0.239, 0.171. Set chamfer MDS: 0.000, 0.000, 0.000. Median nearest-neighbour distance 0.73 in PCA, 0.67 in MDS.

## Controls

Positive: a shadow used as a glyph matches its own orientation at distance 0.000, rank 1.

Negative, random closed curves at the same point budget: top-1 0.409 against the letters' 0.318. Above the letters: the bench cannot tell this set from squiggles.

## The ablation

Whole-stroke removal by skeleton branch extraction, ink removed 5 to 29 per cent. Of 7 matches, 5 survive at rank 1 and 2 fall back.

Fell back: U+0803, U+0808.

## Lineage

NOT ESTABLISHED in this item: no scholarly source has been checked for this set's descent or its letter correspondences, and they are not inferred from glyph similarity. The Unicode block and version are verifiable from the data.

## What this does not establish

Nothing about shape. One typeface unless stated, one draw, a rebuilt object family, no per-letter seed spread.
