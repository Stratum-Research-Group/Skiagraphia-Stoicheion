Skiagraphia-Stoicheion: per-glyph print plates
Built 20 December 2026 from the repository at 41c2d99 (data: glyph bank, 121 glyphs over five scripts).

WHAT IS IN HERE
One folder per script: Phoenician 22, Nabataean 27, Palmyrene 23, Runic 27, Samaritan 22. That is 121 glyphs.
Per glyph, four files:
  <CP>_basic.png     3 panels: glyph, assigned shadow, overlay. 2700 x 947 px.
  <CP>_shadow.png    the assigned shadow alone, with its boundary. 2700 x 1421 px.
  <CP>_advanced.png  2x2: point correspondence, outline coloured by turning angle, turning
                     angle along both contours (median smoothed), overlay. 2700 x 2700 px.
  <CP>_meta.json     the numbers for that glyph and the figure it was read from.
Per script: metrics.csv (every glyph, one row) and MANIFEST.sha256 (every file's hash).

GEOMETRY
Every plate is 4.5 in wide at 600 ppi, so it drops into a 6x9 text block at 100 per cent with no
rescaling. Captions are set as a line inside the plate, 6.5 pt, so they scale with the image. If the
trim changes, one constant in render_print.py changes and the batch re-renders in about 45 seconds.

WHERE THE PICTURES COME FROM
The glyph mask is the bank's, and the bank agrees with panel 1 of the committed per-letter figure at
0.999 to 1.000 per glyph; the agreement is in metrics.csv for every row.
The shadow is read out of panel 2 of the committed per-letter basic figure, which is the only record
of it that exists in the tree.

WHY THERE IS NO REFIT, AND WHY THE ADVANCED PLATE IS NOT THE PAPER'S FOUR-PANEL
The object theta arrays were never tracked. Refitting on the recovered bank masks does not reproduce
the committed numbers: on Phoenician the fit reaches obj 2.4999 and puts U+10900 at rank 20 where the
committed figure has rank 9. The paper's numbers came from a fit on the original masks, so a refit
would put a different answer next to the same shadow.
The ablation cannot be rebuilt either. Recomputing it from the recovered masks gives 0.8730 ink
removed on U+10902 against the committed 0.0846, and it misses the committed value on most glyphs.
So the advanced plate carries only what is recomputed from the two masks it draws: correspondence,
turning angle, overlay. Nothing on it can disagree with the picture.
The shadow index on the basic and shadow plates is the committed assignment, which is the same
shadow the plate draws.

WHAT IS NOT ESTABLISHED
Nothing here re-derives the paper's distances, ranks or ablation. The plates are faithful drawings of
the committed figures at print resolution, not new measurements.
