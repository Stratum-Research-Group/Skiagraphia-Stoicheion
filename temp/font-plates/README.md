# Font-built scripts: plates and their numbers

22 scripts through the whole chain, 656 glyphs, 1968 plates. The PNGs are not committed: about 1.4 GB for all ninety-one is not something a repository should carry.

What is committed is what makes a plate checkable: per glyph its row in `metrics.csv`, its `_meta.json` with shadow index, distance, rank and ablation numbers, the fitted object as `_theta.npy`, and `MANIFEST.sha256` of every file written. The PNGs sit in `/downloads/skiagraphia-font-plates/<script>/` on the box that drew them.

Rebuild any script with

    python3 temp/bench/render_font_plates.py <Script> data/glyphs-font/<Script>.npz <outdir>

Everything on a font-built plate comes from one fit: the object is fitted to that script's own letters, the 27 shadows are projected from it, and each letter is drawn against its nearest shadow. Above 27 letters the one-to-one assignment is not defined, so the rank is 1 by construction and the plates say nearest rather than pretending to a matching.

Same bench as the five recovered scripts: twisted tapered tube on a closed planar Fourier core, K=19 at m=3, point light at three object diameters, silhouette, 27 Fibonacci orientations, roll fixed. The font never touches the projection.

## Scripts done

- Avestan: 54 letters
- Buginese: 23 letters
- Buhid: 18 letters
- Carian: 49 letters
- Elymaic: 22 letters
- Gothic: 27 letters
- Hanunoo: 18 letters
- Hatran: 21 letters
- Lao: 29 letters
- Lycian: 29 letters
- Lydian: 26 letters
- Mandaic: 25 letters
- Mro: 31 letters
- Nko: 33 letters
- Ogham: 26 letters
- Osmanya: 30 letters
- Rejang: 23 letters
- Sogdian: 21 letters
- Tagalog: 17 letters
- Tagbanwa: 16 letters
- Ugaritic: 30 letters
- greek: 88 letters
