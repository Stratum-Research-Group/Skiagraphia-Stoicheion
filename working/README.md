# working/

Per-script-set audit of the projection bench. One directory per script set, one item
delivered at a time.

## What every item carries

- **Scope**: the script set, its letter count, the typeface or typefaces used, and the
  proto-to-modern position of the set.
- **Per letter**: the metrics (assignment distance, matched rank, matched indicator, cover
  fraction, corner count, the descriptor vector) and the visuals (the glyph, its
  best-matching shadow, and the outline run the matching shadow segment covers).
- **Positive controls**: a glyph that must match by construction, and the score it gets.
- **Negative controls**: random closed curves matched for stroke statistics, a glyph with
  its straight run removed, and a label-shuffle.
- **Why block versus curve**: for every letter that matches, the ablation that shows the
  match is caused by the run rather than by ink distribution. Remove the run, re-score, and
  report the change. A letter whose match survives the removal is not a block match and is
  labelled as such.

## What an item may not do

Claim shape recovery. The bench measures stroke geometry; every item says so and reports
the confound it could not remove, including the typeface confound where only one font
exists for the set.
