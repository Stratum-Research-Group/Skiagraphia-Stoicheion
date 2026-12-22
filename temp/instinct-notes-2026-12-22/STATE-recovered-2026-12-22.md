# Ancient/modern script comparison — state at 21 Dec 2026 11:30 SAST

## What exists
- /workspace/ss — clone of Stratum-Research-Group/Skiagraphia-Stoicheion at 2d97c85.
- banks/ — 63 new banks (60 font-built + Han/Hangul/Kana) with manifests carrying font
  name, version, sha256, selection mode ('letters', 'signs' or 'sample') and, for sampled
  ones, the sampling_rule string and the excluded count.
- desc/ — 36-descriptor matrix per bank, marks (Mn/Mc/Me) dropped at extraction.
- descriptors.py — the 36 descriptors, reusing repo contour/turn/corner/Zhang-Suen code.
- build_ancient.py — builder; verified to reproduce committed banks at IoU 1.0000
  (Phoenician, Ugaritic, Runic, Samaritan, Gothic).
- build_rest.py, build_cjk.py — drivers; resumable, skip existing.
- analyze.py — within-family LOO nearest-centroid, permutation null, silhouette, per-script
  recall. Standardises WITHIN the family (corrected 11:30).
- families.json — script -> family/date/structure. Anatolian merged into Aegean.
- within_family.json — last run's numbers.

## Decisions locked by the user
- Ancient band: first attestation up to 500 CE (raised from 1 CE).
- Modern band: everything, not a selection.
- Han/Hangul/kana in as sign banks, with the stated sampling cap (1,000 for Han).
- Drawn sources for Proto-Cuneiform, Sidetic, Khitan, Jurchen, Old Uyghur; drawn banks
  must carry their own manifest marking them reconstructed, not font-derived.
- No ancestry framing in any report.

## Next
1. Drawn sources: Unicode code charts for the 5 blocks, own manifest, marked reconstructed.
2. Cross-family matching on the selected candidates.
3. Optional (awaiting user yes): Mantel against a Northwest Semitic descent tree
   (Naveh 1982, unit branch lengths first).
4. Interior-vs-outline measure the user floated (ring with dot vs plain ring as the test pair).

## Done since (11:32)
- Anatolian merged into Aegean; Aegean re-run: 5 scripts, 1,289 glyphs, LOO 0.597,
  null 0.204, z 18.7, silhouette +0.013.
- Standardisation corrected to WITHIN-family (was global). All earlier family numbers
  superseded; the "modern clusters, ancient does not" claim does not survive.
- Mantel, Northwest Semitic (Naveh 1982), all 10 scripts have banks:
  unit topology r +0.504, p 0.0086; dated branches r +0.306, p 0.124.
  Phoenician-Samaritan 1.90 is the closest pair; Hebrew 2.22/2.28/2.36 from
  Nabataean/Hatran/Elymaic and 4.81/5.04 from Samaritan/Phoenician.
- mantel.py holds the tree, the label-permutation null and NODES2 (Daniels-style
  two-branch Aramaic) for the robustness check.

## Next
1. Encode Greek and the West (Daniels 1996) and Brahmic (Daniels/Salomon) trees; run.
2. Tibetan-derived tree with the circularity stated, not reported as a finding.
3. No tree for Egyptian, Cuneiform or Aegean; report that rather than inventing one.
4. Drawn sources for Proto-Cuneiform, Sidetic, Khitan, Jurchen, Old Uyghur, own manifest.
5. Cross-family matching on the selected candidates.

## Mantel results (11:33)
All ten Northwest Semitic scripts have banks (none dropped).
- Naveh flat, unit: r +0.504, p 0.0086.
- Daniels two-branch, unit: r +0.424, p 0.0116.
- Aramaic block alone (8 scripts): Daniels r +0.068, p 0.778; Naveh undefined (star tree,
  every pair 2 steps, no internal structure).
CONCLUSION: the ten-script correlation is the deep Phoenician/Paleo-Hebrew vs Aramaic split.
Inside Aramaic, form carries no lineage signal. Never quote 0.504 without 0.068.
Hebrew is 4.00 from Imperial Aramaic (its stated parent) and 2.22 from Nabataean.

## Next (unchanged, in order)
1. Greek and the West tree (Daniels 1996) + block-only test, carefully.
2. Brahmic tree (Daniels/Salomon) + block-only test, carefully.
3. Tibetan-derived tree, labelled circular in the report itself.
4. Drawn sources for Proto-Cuneiform, Sidetic, Khitan, Jurchen, Old Uyghur.
5. Cross-family matching on the selected candidates.

## Covariate work (11:52)
- 147 scripts with banks (44 ancient, 103 modern).
- recall ~ log(bank size): +0.249 raw, +0.218 balanced to 20/script.
- recall ~ within-script spread: +0.028 overall, +0.258 ancient, -0.025 modern.
- recall ~ FAMILY SIZE (scripts per family): -0.480 raw, -0.448 balanced.
- partial recall ~ log(size) | family size: +0.152 raw, +0.123 balanced.
=> family size carries the signal; inventory size does not survive it. z is NOT a
   cross-family statistic (null mean ~1/k). CONVENTION: balanced accuracy primary,
   unbalanced beside it, z only within a family.
- Balanced accuracies barely move (mean |change| 0.04): Egyptian 0.927->0.900,
  Indic North 0.310->0.279, Greek 0.232->0.227, East Asian 0.593->0.523, etc.
  Full table in family_table.json.
- Within-era matched-size (Egyptian/Aegean/Cuneiform, 20/script, 220 glyphs):
  script-level acc 0.564 z 22.1; family-level acc 0.677 z 7.7 (chance 0.33);
  family recall Cuneiform 0.883, Aegean 0.68, Egyptian 0.467.
  Confusion: Egyptian->Aegean 24, Aegean->Egyptian 27, Cuneiform near clean.
  Largest single attractor from Egyptian: Anatolian Hieroglyphs 18/60, then Ugaritic 14.

## Maya / Americas scope (11:53)
- Maya: L2/26-145R3 v1.2 (2026-09-01), Pallan/Glass/Tamignaux/Sahler. Codical Postclassic
  subset, Dresden/Madrid/Paris, 496 signs in v1.2 (UTC#189 counted 477+4+32 controls =
  513 code points, U+15500..U+156DC, U+156EC..U+156EF, controls U+156F0..U+1570F).
  Names derived from code points; Appendix B concordance incl. Thompson 1962. Marked
  "IN PROGRESS DRAFT - Not for citation"; provisional, NOT in Unicode 18.0.0.
  -> bank would be the first unencoded-proposal bank; label accordingly.
- Mixtec/Aztec: only closed calendrical sets (20 day signs, year/month, quantities, name
  glyphs). Bankable as a "calendrical sign set", not as a script; keep out of family table.
- Moche: Donnan & McClelland 90+ iconographic SUBJECT categories; contested proto-writing
  (lima beans). No sign inventory. Andean systems stay out.

## Mesoamerica scope (11:53)
- Olmec/Cascajal: CS numbering from Rodriguez Martinez et al. 2006 (28 signs); renumbered by
  Mora-Marin 2009 (CS4-CS10) and 2020 (CS18/CS28 redefined, CS27->CS15, fifth sign -> CS16).
  One serpentinite block, ~62 glyphs, no context. Contested: Science 2007 "Did the Olmec Know
  How to Write?" (Bruhns & Kelker), archaeometric authenticity work, FAMSI hosts debate.
  -> provisional 28-sign bank only; never in a family table.
- Isthmian/Epi-Olmec: Macri, "A Sign Catalog of the Isthmian Script" (2017), MS numbering
  (Macri-Stark). ~175 unique signs, ~700 tokens, five texts (La Mojarra Stela 1, Feldspar
  Mask, Tuxtla Statuette, Ceramic Mask, Chiapa de Corzo Sherd). Macri's own caveat: sign
  counts and boundaries approximate in an undeciphered, eroded corpus. J&K 1993 decipherment
  contested. -> the stronger Mesoamerican bank after Maya.
- All three (Maya/Isthmian/Olmec) unencoded -> reconstruction track, unencoded-proposal label.

## Origin axis (11:54)
- origin.json: 154 scripts -> accreted/derived/designed/unknown with source tags
  (DB96 = Daniels & Bright 1996; SS = ScriptSource; named inventors). Page refs NOT verified.
  Counts: 101 derived, 49 designed, 10 accreted, 6 unknown.
  Unsure/flagged: Ogham (unknown), Brahmi (derivation disputed), Khitan/Jurchen, Yi, Nushu,
  Cypriot, Meroitic, Proto-Cuneiform, Linear A.
- origin_test.py: recall_bal ~ log(n) + family size + origin -> dR2 +0.025, perm p 0.202 (n.s.)
  coefs vs derived: accreted +0.230, designed +0.074, unknown +0.010.
- spread ~ controls + origin -> dR2 +0.063, perm p 0.020 (significant).
- Means: accreted recall .729/spread 7.08/median bank 1000; designed .562/5.00/48;
  derived .401/4.62/44.
- Origin x band: accreted 4 anc/3 mod; designed 4 anc/39 mod; derived 34 anc/61 mod.
=> origin does not explain separability; it explains within-script shape variance only.

## Origin within-family (11:59) + seed spread
- Indic North: ALL 26 derived -> no origin variation, comparison impossible.
- Himalayan/Tibetan-derived (6: 4 derived, 2 designed): no origin effect (recall p .34, spread p .40).
- East Asian (11: 3 accr, 4 des, 4 der): single-seed p .021 DOES NOT SURVIVE -> 10 seeds p .074-.664,
  median .386. Ordering stable 10/10 (accreted > designed > derived). Report as direction only.
- Aegean, Egyptian: nothing (too small).
- seed_spread.json: balanced acc sd 0.014-0.059 per family (Aegean widest 0.410-0.630).
  Top (Egyptian .90-.95, Himalayan, Cuneiform, Semitic) and bottom (Greek .15-.24, Aramaic .20-.27)
  are safe; MIDDLE IS UNRESOLVED (Aegean overlaps 5 families).
- CONVENTION: balanced acc = mean+sd over 10 fixed seeds, unbalanced beside it; never rank
  families whose seed ranges overlap.

## Plasma claim + projections (22 Dec 08:45)
- CLAIM + GATE (in the report at 08:41): G1 vocabulary sharing (k=20 clusters, 20/script,
  families per cluster vs script-label permutation null); G2 motif recurrence
  (circle-with-dot across families vs random hits). Both must pass.
- G1 on 91 banks: observed 12.85 families/cluster, null 15.86 (sd .24), z -12.5 -> FAILS
  in the opposite direction (clusters are family-concentrated).
- G2 on 91 banks: 24 hits in 9/20 families, null 11.07 (sd 1.53), p(excess) .96 -> FAILS.
- Detector history: v1 fired on 52% of Egyptian (two-counter letters B/8/theta). v2 requires
  exactly 2 ink components, ring circularity>=.55, dot 3-45% of ring area, centred. v2 initially
  missed the Egyptian sun disk U+131F3 (hole/filled .88 vs .75 cap) + stale __pycache__.
  Fixed: 1/1071 in Egyptian. Sign banks total 17/10,542.
- Scope: fonts cannot test a petroglyph claim. Needs rock-art images (reconstruction track).
- Plates: fig-91-centroids.png (best), fig-91-banks-pca.png, fig-ancient-band-pca.png,
  fig-motif-by-family.png, motif-hits.png, egypt-rings.png. Scripts: project91.py, plates2.py,
  conv.py, motif2.py, motif_new.py. Corpus labelled b2b5099 (== 2d97c85 for glyphs-font).
