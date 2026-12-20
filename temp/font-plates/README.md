# Font-built scripts: plates and their numbers

Eleven scripts are through the whole chain so far: Greek, Gothic, Ogham, Lydian, Lycian, Ugaritic,
Hatran, Elymaic, Sogdian, Mandaic, Carian. 1,251 plates, about 210 MB at print resolution.

The PNGs are not committed. 1,251 plates is 210 MB for eleven scripts and the full ninety-one would be
about 1.4 GB, which is not something a repository should carry. What is committed here is what makes
the plates checkable: per glyph its row in `metrics.csv`, its `_meta.json` with the shadow index, the
distance, the rank and the ablation numbers, the fitted object as `_theta.npy`, and the
`MANIFEST.sha256` of every file that was written.

Where the PNGs are: `/downloads/skiagraphia-font-plates/<script>/` on the box that drew them. Rebuild
any script with

    python3 temp/bench/render_font_plates.py <Script> data/glyphs-font/<Script>.npz <outdir>

Everything on a font-built plate comes from one fit: the object is fitted to that script's own
letters, the 27 shadows are projected from it, and each letter is drawn against its nearest shadow.
Above 27 letters the one-to-one assignment is not defined, so the rank is 1 by construction and the
plates say nearest rather than pretending to a matching.

Same bench as the five recovered scripts: twisted tapered tube on a closed planar Fourier core, K=19
at m=3, point light at three object diameters, silhouette, 27 Fibonacci orientations, roll fixed. The
font never touches the projection.
