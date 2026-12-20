# The glyph bank: schema, where it is pinned, and what is still a choice

`data/glyphs/<Script>.npz` is produced by `data/build_glyphs.py` and checked by
`data/verify_glyphs.py`. Both run from the repository root:

    python3 data/build_glyphs.py
    python3 data/verify_glyphs.py

Everything the builder pins lives in one block at the top of `build_glyphs.py`. This file
records why each value is what it is, so a later change is made in one place and with the
reason in hand.

## What is in the bank today

Five scripts, 121 glyphs, built from the 242 letter figures tracked in the tree.

| script | source directory | glyphs | ids | codepoints |
| --- | --- | --- | --- | --- |
| Nabataean | `temp/nabataean/letters` | 27 | `10880`–`1089A` | U+10880–U+1089A |
| Palmyrene | `temp/palmyrene/letters` | 23 | `10860`–`10876` | U+10860–U+10876 |
| Phoenician | `working/phoenician/letters` | 22 | `10900`–`10915` | U+10900–U+10915 |
| Runic | `temp/runic/letters` | 27 | `16A0`–`16B9` | U+16A0–U+16B9 |
| Samaritan | `temp/samaritan/letters` | 22 | `0800`–`0815` | U+0800–U+0815 |

The 242 files are 121 glyphs twice over: `_basic.png` and `_advanced.png`. Samaritan also
carries a third three-panel figure per glyph, `<id>.png`, written by `audit.py` before the
general pipeline existed. The two figures per glyph are the same mask drawn at two sizes,
which is what makes the cross-check in the manifest possible.

## The schema

| field | dtype | shape | what it is |
| --- | --- | --- | --- |
| `r` | `uint8` | (n, 2048) | packed bits, bitorder `big`, row-major, 128x128 |
| `gid` | `<U64` | (n,) | stable glyph id, unique inside the script, never renumbered |
| `script` | `<U64` | (n,) | script key, repeated per row |
| `cp` | `<i8` | (n,) | Unicode codepoint, `-1` where the script has none |
| `role` | `<U7` | (n,) | `primary` |
| `res` | `<i8` | () | storage resolution, 128 |
| `schema` | `<i8` | () | 2 |

The keys are `(script, gid)`. `cp` is an optional attribute, not an index: a script with
no Unicode encoding is representable, and a disputed inventory never has to agree on an
order, because `gid` comes from the source image's own name and is never derived from a
position in a list.

### Where each part is pinned

- **`r`, packed bits, 128x128.** `fit.py:9-12` and `fit_object.py:50-54` both do
  `np.unpackbits(d['r'][i])[:res*res].reshape(res,res)`, with `res = bench.RES_SCORE = 128`
  (`bench.py:16`). `np.unpackbits` requires a `uint8` input, so the dtype is not a choice.
  128*128/8 = 2048 bytes a row. The same convention is already committed in
  `temp/pool_fixed.npz` (`r` is `uint8 (400, 2048)`), and `pipeline.py:52` packs the random
  curves the same way.
- **Storage resolution 128, not 64.** `bench.py:16` sets `RES_FIT, RES_SCORE = 64, 128`;
  `fit.py:47-48` derives the 64 grid from the stored mask by 2x max-pooling
  (`downsample`), so the bank must be stored at 128. Storing 64 would silently break the
  fit, because `glyph_set` slices `[:128*128]` and would read past the end of a 64 row.
- **`role`.** `fit.py:10` and `fit_object.py:51` skip any row whose
  `str(d['role'][i]) != 'primary'`. The comparison goes through `str()`, so the array must
  be a unicode dtype (`<U7`), not bytes.
- **`cp`.** `int(d['cp'][i])` in both loaders, so any integer dtype loads; `int64` is
  written. The four scripts use `cp` only as a label (`f"U+{cp:04X}"`).
- **Bit order `big`.** The default in both `np.packbits` and `np.unpackbits`, and the
  convention of `temp/pool_fixed.npz`, so no loader passes `bitorder`.
- **Row order.** Not pinned by any loader. Rows are sorted by `gid` ascending. Order
  affects nothing but tie-breaking in the Hungarian assignment and the index labels in
  `fit_object`'s `table`.

## Ambiguities, and the option taken

**1. The repository tracks no glyph raster.** The only letter images in the tree are the
per-letter diagnostic figures the pipeline wrote: `pipeline.py`'s `advanced.basic` (three
panels) and `advanced.advanced` (four panels), and `audit.py`'s own three-panel figure.
Panel 1 of the three-panel figure, and panel 2 of the four-panel figure, is `imshow()` of
the 128x128 bank mask itself. The builder reads the mask back out of that panel.

The alternative, re-rendering each codepoint from a font, is worse on two counts: the font
and the renderer are not recorded anywhere in the tree, and a font stack is exactly the
kind of dependency that makes two machines disagree. Reading the panel puts no renderer
between the machines at all.

The cost is that the bank is a recovery, not a rebuild: if the figures are deleted or
regenerated with a different layout, the builder has nothing to read. It is checked
against the committed per-letter numbers, not against a font (see below).

**2. No preprocessing is applied.** The builder binarises nothing, crops nothing, centres
nothing, pads nothing and normalises nothing. The mask in the panel is the array the
pipeline held, and that array is what the bank stores.

This matters because the paper states the normalisation for both sides of the comparison:
"Each glyph and each projected shadow is centred on the mean of its boundary points and
scaled to unit root-mean-square radius" (`paper.md`, section 3). The glyph side of that
normalisation happened upstream of the bank and cannot be undone from a panel. Re-applying
`diagnose.renorm` inside the builder would normalise a normalised mask and move every
number the paper reports.

The mismatch between the two sides is real and is already the subject of
`temp/measure-diagnosis.md`: `bench.raster` centres on the mean of *all* projected surface
points, while the glyph side is (per the paper) centred on its *boundary* points, and
`diagnose.renorm` exists to put both on boundary points. That choice stays downstream,
where it is visible, and is not baked into the bank.

**3. Only `primary` rows exist.** The `role` field exists because the paper describes a
held-out instance (a second typeface, or a deterministic hand variant of the same outline).
No figure for a held-out variant is tracked, so the bank cannot carry one. The four
scripts skip non-primary rows, so a primary-only bank is complete for them; the held-out
arm cannot be run from this bank.

**4. `cp` is `-1` where a script has none.** The default rule reads the id as hex, which
is what the current five inventories do. `data/glyphs/inputs.json` (optional, absent today)
overrides it per script directory:

    {"proto-sinaitic": {"codepoint": "none", "script": "Proto-Sinaitic"}}

Note for the four scripts: they label with `f"U+{cp:04X}"`, which prints `U+-001` for a
script with no codepoints. The one-line change is to label from `gid` when `cp < 0`; the
metric does not depend on the label.

**5. Panel decode constants.** Ink is a panel pixel above 127 on an 8-bit integer luma
computed with weights (299, 587, 114), so no PIL `convert("L")` behaviour can drift between
versions. A source cell takes the mean of the panel pixels whose centres fall inside it and
is ink when that mean is above 127, compared as `2*sum > 255*count` in integers. Averaging
matters: sampling a single pixel instead costs several pixels per glyph on the denser
panels, and the ablation is sensitive to a handful of pixels.

The panel box is found by an exhaustive search over +-2 pixels around the detected panel,
scored by the number of panel pixels a box-filtered render of the recovered mask fails to
explain, with ties broken on the summed residual. The search is calibrated once per figure
class (same image size, panel count and panel box) and each file is re-scored against it, so
a shifted layout is still caught: a file that scores above 2 per cent of its panel triggers
its own wider search. Per-file boxes are recorded in the manifest.

**6. Byte-level determinism.** `np.savez` stamps the current time into the zip, so two runs
of the same data would hash differently. The builder writes the zip itself: fixed
timestamps, stored (not compressed), and a `.npy` header it builds, so the bytes depend on
the arrays alone. numpy and Pillow versions are recorded in the manifest but cannot change
the bytes. Rebuilds on one machine are byte-identical; that is the property the manifest
hash is meant to test across machines.

## How the bank is verified

`data/verify_glyphs.py` loads every glyph through `temp/bench/fit.glyph_set` (the load path
`fit.py`, `fit_object.py`, `audit.py` and `diagnose.py` share) and recomputes the
per-letter quantities the committed `metrics.csv` already records:

| quantity | written by | what it depends on |
| --- | --- | --- |
| `cover` / `cover_fraction` | `audit.longest_run` on the resampled outline | the mask, alone |
| `run_pts` / `run_len` | the same run in points | the mask, alone |
| `ink_removed` | `audit.ablate`, whole-stroke removal | the mask, alone |
| `ink` (Phoenician) | `m.mean()` | the mask, alone |
| `corners` (Phoenician) | `audit.corners` | the mask, alone |

An exact float match on all of them means the recovered mask is the mask the pipeline
loaded. Current result: 121 of 121 glyphs exact, across all five scripts.

The manifest also records a cross-check: the advanced figure of the same glyph is decoded
separately and compared. 99 of 99 glyphs that have an advanced figure decode to the same
mask. (The advanced panel is a higher upsampling of the same array and its render is not a
box filter at that scale, so its `model_mismatch` is not zero; mask equality, not that
score, is the check there.)

End to end, the real consumers were run against the bank:
`fit_object.py --mode real --glyphs data/glyphs/Samaritan.npz --budget 40 --nulls 0` fits
22 letters and returns an objective, and `fit.run("Samaritan", budget=40)` returns a theta.

## How a new script arrives

1. A directory of images at `temp/<name>/letters/` or `working/<name>/letters/`, one image
   per glyph, whose stem is the glyph id (`<gid>.png`, or `<gid>_basic.png` with
   `<gid>_advanced.png` alongside).
2. Optionally an entry in `data/glyphs/inputs.json` for that directory name:
   `codepoint` (`hex` default, or `none`), `mode` (`auto` default, `panel`, or `raster`),
   `script` (display name; default is the directory name with its first letter capitalised).
3. `python3 data/build_glyphs.py`. Every directory found becomes one `<Script>.npz`.

`mode: raster` is the path for a plain glyph image: binarise, centre on the boundary mean,
scale to unit RMS boundary radius, rasterise at 128 on a normalised half-width of 2.2,
which is the paper's normalisation and what `bench.raster` and `diagnose.renorm` implement.
No set tracked today uses it.

## The path caveat

The four scripts load `../data/glyphs/<Script>.npz`. Run from `temp/bench`, that resolves
to `temp/data/glyphs`, but the bank lives at the repository root, `data/glyphs`, beside
`working/`. The relative paths in the scripts are stale in the same way for `../working`,
which also lives at the root. Two ways to close it, both one line:

- from `temp/bench`, make the root reachable: `ln -s ../data temp/data`; or
- change `../data` to `../../data` at `fit.py:45`, `audit.py:105`, `diagnose.py:31`,
  `pipeline.py:65`, `null_family.py:7`, `turning_null.py:8`, and the usage line in
  `fit_object.py:18`.

The bank was built at the root because that is where `working/` and the rest of the durable
tree sit; `temp/README.md` calls `temp/` provisional and due to be rearranged.
