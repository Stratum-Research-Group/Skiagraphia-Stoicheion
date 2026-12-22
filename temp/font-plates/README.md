# Font-built scripts: plates and their numbers

Every font-built script now has plates: the 91 scripts in `data/glyphs-font` plus `greek/`,
92 directories in all, 7,303 letters, 21,909 PNG plates. They are committed here, under
each script's folder.

Alongside the plates is what makes a plate checkable: per glyph its row in `metrics.csv`, its
`_meta.json` with shadow index, distance, rank and ablation numbers, the fitted object as
`_theta.npy`, `STACK.json` naming the library versions and bench settings that produced it, and
`MANIFEST.sha256` of every file written.

Rebuild any script with

    python3 temp/bench/render_font_plates.py <Script> data/glyphs-font/<Script>.npz <outdir>

Everything on a font-built plate comes from one fit: the object is fitted to that script's own
letters, the 27 shadows are projected from it, and each letter is drawn against its nearest shadow.
Above 27 letters the one-to-one assignment is not defined, so the rank is 1 by construction and the
plates say nearest rather than pretending to a matching.

Same bench as the five recovered scripts: twisted tapered tube on a closed planar Fourier core,
K=19 at m=3, point light at three object diameters, silhouette, 27 Fibonacci orientations, roll
fixed. The font never touches the projection.

## Two things a reader should know before comparing numbers

**The fit is not reproducible across library versions.** `STACK.json` in each folder names the
numpy, scipy and matplotlib that drew it. Redrawing a set under a different stack lands on a
different fit: a Gothic redraw under numpy 2.2.6 / scipy 1.15.3 gave objective 3.0824 with every
per-letter number different from the set committed on 21 Dec. Numbers are comparable within a
folder, not across folders drawn on different stacks. The 22 sets committed before 22 Dec carry no
`STACK.json`; their stack was not recorded and cannot be recovered.

**Yi used a staged fit.** Its 1,165 letters make one 900-evaluation run outlive the machine's
call limit, so the search ran in four stages, each starting from the population the previous stage
ended with. Budget, bounds, popsize and seed are unchanged; only the trajectory differs from a
single uninterrupted run. `Yi/STACK.json` records it.

## Scripts done

- Adlam: 68 letters
- Arabic: 310 letters
- Armenian: 78 letters
- Avestan: 54 letters
- Balinese: 54 letters
- Bamum: 649 letters
- Batak: 38 letters
- Bengali: 51 letters
- Bhaiksuki: 46 letters
- Brahmi: 51 letters
- Buginese: 23 letters
- Buhid: 18 letters
- Carian: 49 letters
- Chakma: 37 letters
- Cham: 52 letters
- Cherokee: 172 letters
- Coptic: 120 letters
- Cypriot: 55 letters
- Deseret: 80 letters
- Devanagari: 86 letters
- Duployan: 101 letters
- Elbasan: 40 letters
- Elymaic: 22 letters
- Ethiopic: 453 letters
- Georgian: 173 letters
- Glagolitic: 130 letters
- Gothic: 27 letters
- Grantha: 55 letters
- greek: 88 letters
- Gujarati: 49 letters
- Gurmukhi: 48 letters
- Hanunoo: 18 letters
- Hatran: 21 letters
- Hebrew: 37 letters
- Javanese: 47 letters
- Kaithi: 45 letters
- Kannada: 52 letters
- Kharoshthi: 37 letters
- Khmer: 35 letters
- Khojki: 43 letters
- Khudawadi: 47 letters
- Lao: 29 letters
- Lepcha: 41 letters
- Limbu: 43 letters
- Lisu: 46 letters
- Lycian: 29 letters
- Lydian: 26 letters
- Mahajani: 35 letters
- Malayalam: 66 letters
- Mandaic: 25 letters
- Manichaean: 36 letters
- Marchen: 59 letters
- Medefaidrin: 64 letters
- Miao: 89 letters
- Modi: 48 letters
- Mongolian: 132 letters
- Mro: 31 letters
- Multani: 37 letters
- Myanmar: 117 letters
- Nabataean: 31 letters
- Newa: 54 letters
- Nko: 33 letters
- Ogham: 26 letters
- Oriya: 52 letters
- Osage: 72 letters
- Osmanya: 30 letters
- Palmyrene: 23 letters
- Phoenician: 22 letters
- Rejang: 23 letters
- Runic: 83 letters
- Samaritan: 25 letters
- Saurashtra: 50 letters
- Sharada: 48 letters
- Shavian: 48 letters
- Siddham: 51 letters
- Sinhala: 59 letters
- Sogdian: 21 letters
- Soyombo: 45 letters
- Sundanese: 37 letters
- Syriac: 35 letters
- Tagalog: 17 letters
- Tagbanwa: 16 letters
- Takri: 44 letters
- Tamil: 35 letters
- Telugu: 55 letters
- Thaana: 39 letters
- Tifinagh: 57 letters
- Tirhuta: 47 letters
- Ugaritic: 30 letters
- Vai: 274 letters
- Wancho: 44 letters
- Yi: 1165 letters
