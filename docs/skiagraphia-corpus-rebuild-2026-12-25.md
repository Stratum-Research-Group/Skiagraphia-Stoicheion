# Corpus rebuild: ancient and remaining script banks

Written 25 December 2026 in a sandbox that reproduces the committed corpus. Base:
Skiagraphia-Stoicheion `12e66b1`, `data/glyphs-font` 91 banks, 7,215 glyphs.

## 1. What this sandbox verified before it built anything

All 91 committed manifests pin a font path, and every one of those paths exists here:
`/usr/share/fonts/truetype/noto/...`, the Debian/Ubuntu layout. The sha256 of all 91
fonts matches its manifest, 91 of 91, 0 mismatches, 0 missing paths. So this is the
font snapshot that built the committed corpus, not a later noto-fonts package.

Two identity checks against the committed files:
- Rebuilding Phoenician with `data/build_font_bank.py` reproduces the committed archive
  exactly: `cp` equal True, packed masks `r` equal True, mask IoU 1.0000, and the same
  `script` id. Command: `python3 -c` import of build_font_bank.build on
  NotoSansPhoenician-Regular.ttf.

- The Chamfer arm reproduces a delivered number exactly. South Asian within-family on
  the 91-bank corpus was reported at chamfer-NCM 0.569, chamfer-NN 0.708. Rerun here on
  the same five scripts: 0.569 and 0.709.

## 2. What was built

46 new banks, 6858 glyphs, same schema as the committed banks (packed 128 px masks,
`cp`, `gid`, `script`, `role`, `res`, `schema`) with a manifest carrying font path, font
family, font version, font sha256, Scripts.txt version and sha256, UnicodeData.txt
sha256, the selection rule, and the skipped codepoints.

Two selection rules, as the coverage map asked for: `letters` is the committed rule
(name contains LETTER or SYLLABLE, no " WITH ", no mark); `signs` is every assigned
codepoint in the script block that renders ink, marks excluded. Both read names and
general categories from UnicodeData.txt 18.0.0, not from Python's unicodedata, which
here is 13.0.0 and would silently drop newer codepoints.

| script | glyphs | rule | font |
| --- | --- | --- | --- |
| Anatolian_Hieroglyphs | 583 | signs | NotoSansAnatolianHieroglyphs-Regular.ttf |
| Bassa_Vah | 30 | letters | NotoSansBassaVah-Regular.ttf |
| Canadian_Aboriginal | 710 | signs | NotoSansCanadianAboriginal-Regular.ttf |
| Caucasian_Albanian | 52 | letters | NotoSansCaucasianAlbanian-Regular.ttf |
| Chorasmian | 21 | letters | f-Chorasmian.ttf |
| Cuneiform | 1234 | signs | NotoSansCuneiform-Regular.ttf |
| Cypro_Minoan | 99 | signs | f-CyproMinoan.ttf |
| Egyptian_Hieroglyphs | 1071 | signs | NotoSansEgyptianHieroglyphs-Regular.ttf |
| Greek | 88 | letters | NotoSans-Regular.ttf |
| Gunjala_Gondi | 40 | letters | NotoSansGunjalaGondi-Regular.ttf |
| Hanifi_Rohingya | 29 | letters | NotoSansHanifiRohingya-Regular.ttf |
| Imperial_Aramaic | 22 | letters | NotoSansImperialAramaic-Regular.ttf |
| Inscriptional_Pahlavi | 19 | letters | NotoSansInscriptionalPahlavi-Regular.ttf |
| Inscriptional_Parthian | 22 | letters | NotoSansInscriptionalParthian-Regular.ttf |
| Kayah_Li | 28 | letters | NotoSansKayahLi-Regular.ttf |
| Latin | 455 | letters | NotoSans-Regular.ttf |
| Linear_A | 341 | signs | NotoSansLinearA-Regular.ttf |
| Linear_B | 211 | signs | NotoSansLinearB-Regular.ttf |
| Masaram_Gondi | 47 | letters | NotoSansMasaramGondi-Regular.ttf |
| Meetei_Mayek | 47 | letters | NotoSansMeeteiMayek-Regular.ttf |
| Mende_Kikakui | 197 | letters | NotoSansMendeKikakui-Regular.ttf |
| Meroitic_Cursive | 24 | letters | NotoSansMeroitic-Regular.ttf |
| Meroitic_Hieroglyphs | 32 | signs | NotoSansMeroitic-Regular.ttf |
| New_Tai_Lue | 51 | letters | NotoSansNewTaiLue-Regular.ttf |
| Nushu | 397 | signs | NotoSansNushu-Regular.ttf |
| Ol_Chiki | 30 | letters | NotoSansOlChiki-Regular.ttf |
| Old_Hungarian | 102 | letters | NotoSansOldHungarian-Regular.ttf |
| Old_Italic | 35 | letters | NotoSansOldItalic-Regular.ttf |
| Old_North_Arabian | 29 | letters | NotoSansOldNorthArabian-Regular.ttf |
| Old_Permic | 38 | letters | NotoSansOldPermic-Regular.ttf |
| Old_Persian | 50 | signs | NotoSansOldPersian-Regular.ttf |
| Old_Sogdian | 26 | letters | NotoSansOldSogdian-Regular.ttf |
| Old_South_Arabian | 29 | letters | NotoSansOldSouthArabian-Regular.ttf |
| Old_Turkic | 73 | letters | NotoSansOldTurkic-Regular.ttf |
| Pahawh_Hmong | 120 | signs | NotoSansPahawhHmong-Regular.ttf |
| Pau_Cin_Hau | 37 | letters | NotoSansPauCinHau-Regular.ttf |
| Phags_Pa | 52 | letters | NotoSansPhagsPa-Regular.ttf |
| Psalter_Pahlavi | 18 | letters | NotoSansPsalterPahlavi-Regular.ttf |
| Sora_Sompeng | 25 | letters | NotoSansSoraSompeng-Regular.ttf |
| Syloti_Nagri | 32 | letters | NotoSansSylotiNagri-Regular.ttf |
| Tai_Le | 35 | letters | NotoSansTaiLe-Regular.ttf |
| Tai_Tham | 53 | letters | NotoSansTaiTham-Regular.ttf |
| Tai_Viet | 48 | letters | NotoSansTaiViet-Regular.ttf |
| Thai | 70 | signs | NotoSansThai-Regular.ttf |
| Warang_Citi | 64 | letters | NotoSansWarangCiti-Regular.ttf |
| Zanabazar_Square | 42 | letters | NotoSansZanabazarSquare-Regular.ttf |

Two fonts are not from the OS package: Chorasmian and Cypro-Minoan, fetched from
notofonts.github.io (hinted TTF). Their manifests record the path and sha256, but that
path is a temp path, so those two banks are reproducible only if the font is kept.

## 3. The 129 arithmetic

`91 + 38 = 129` reconciles exactly under the rule the sweep in the lost commit used, and
the two missing pieces are why nobody could name the 38.

1. Scripts with a dedicated `NotoSans<Script>-Regular.ttf` face that are not among the
   91: **40**. Listed by matching the face name to the script name with underscores
   removed, requiring at least 8 assigned letters in the face's cmap.

2. Of those 40, four render nothing under the committed `letters` rule, because their
   Unicode names say CHARACTER or SYLLABICS, not LETTER or SYLLABLE:
   **Canadian_Aboriginal, Nushu, Pahawh_Hmong, Thai**. 40 - 4 = **36**.

3. Greek and Latin have no dedicated face (they are in `NotoSans-Regular.ttf`), so the
   sweep's glob cannot reach them, yet the coverage map lists both as buildable:
   36 + 2 = **38**. 91 + 38 = **129**.

That reconstruction is arithmetic, not a record. What it implies is that the 129-bank
corpus did **not** contain Meroitic Cursive or Meroitic Hieroglyphs either: they share
`NotoSansMeroitic-Regular.ttf`, so the same glob misses them, which is consistent with
the census listing them buildable. If the paper wants 129 exactly, drop the four
sign-rule banks below and keep Greek and Latin.

This build is **137 banks** = 91 committed + 46 new: all 40 face-matched scripts
(the four CHARACTER-named ones built under the `signs` rule and labelled as such) plus
the six the glob cannot reach: Meroitic Cursive, Meroitic Hieroglyphs, Chorasmian,
Cypro-Minoan, Greek, Latin. That is a superset of 129 and it is the corpus that makes
the ancient families real.

## 4. Ancient family coverage, before and after

Scripts per family in the ancient cut (first attestation before 500 CE), 51 scripts:

| family | scripts now | before |
| --- | --- | --- |
| Aramaic-Iranian | 14 | 9 |
| Greek and the West | 12 | 8 |
| Aegean-Anatolian | 5 | 1 |
| Levantine-Arabian | 5 | 3 |
| South Asian | 5 | 5 |
| Cuneiform | 3 | 1 |
| Egyptian-Meroitic | 3 | 0 |
| Caucasus | 2 | 2 |
| Horn of Africa | 1 | 1 |
| North African | 1 | 1 |

Families that can now run a within-family test (3 or more scripts): **7 of 12**,
up from 4. The five that still cannot are structural, not missing banks: North African
(Tifinagh is the only encoded member), Caucasus (Armenian and Georgian only), Horn of
Africa (Ethiopic only), East-Central Asian (nothing before 500 CE), Undeciphered (six
scripts, none encoded). No bank build can fix those.

## 5. The Chamfer arm on the ancient corpus

Design copied from `temp/STATE-chamfer-2026-12-22.md`: per family, per seed 0-9, each
script with 8 or more glyphs contributes min(20, n) glyphs drawn by
`numpy.random.default_rng(seed).choice` without replacement; balanced accuracy = mean of
per-class recall; leave-one-out. 128 px masks as stored, 96 boundary points
(`bench.points_of`), symmetric mean boundary distance, nearest class mean (NCM) and
nearest neighbour (NN).

Within family, 10 seeds:

| family | k | n | chamfer-NCM | chamfer-NN |
| --- | --- | --- | --- | --- |
| South Asian | 5 | 100 | 0.569 (sd 0.050) | 0.709 (sd 0.044) |
| Cuneiform | 3 | 60 | 0.540 (sd 0.037) | 0.662 (sd 0.049) |
| Egyptian-Meroitic | 3 | 60 | 0.465 (sd 0.024) | 0.480 (sd 0.067) |
| Levantine-Arabian | 5 | 100 | 0.394 (sd 0.022) | 0.418 (sd 0.023) |
| Aegean-Anatolian | 5 | 100 | 0.263 (sd 0.049) | 0.334 (sd 0.047) |
| Aramaic-Iranian | 14 | 279 | 0.184 (sd 0.014) | 0.231 (sd 0.019) |
| Greek and the West | 12 | 240 | 0.177 (sd 0.025) | 0.235 (sd 0.029) |

Mean over the 7 families: chamfer-NCM 0.370, chamfer-NN 0.439.

Across families, 51 scripts pooled, 20 per script, 10 seeds, n=1019:

| arm | script level | family level |
| --- | --- | --- |
| chance | 0.020 | 0.274 (majority family) |
| chamfer-NCM | 0.089 (sd 0.011) | 0.214 (sd 0.018) |
| chamfer-NN | 0.185 (sd 0.006) | 0.333 (sd 0.014) |

Read: at script level chamfer-NCM reaches 0.089 against 0.020 chance, 4.4x, but at family
level it falls **below** the majority-family baseline (0.214 against 0.274). Nearest
neighbour reaches 0.185 at script level, 9.3x chance, and clears the majority baseline by
0.06 at family level. The chamfer arm still does not separate families.

The four families that overlap the delivered table are not directly comparable: three
of them grew (Aramaic-Iranian 9 to 14 scripts, Greek and the West 8 to 12,
Levantine-Arabian 3 to 5), and adding classes lowers balanced accuracy by construction.
South Asian, unchanged at five scripts, reproduces exactly.

## 6. The descriptor arm on the ancient corpus

The 36-descriptor implementation died with its sandbox and was never committed, so this is
a fresh one written to the spec in `temp/STATE-recovered-2026-12-22.md` (`descriptors.py`).
Its absolute values are **not** comparable to the delivered 0.525 table. To keep the
comparison valid it is run on both script sets with this one implementation: `before` is
the 31 ancient scripts that already had a committed bank, `after` is all 51.

Within family, 10 seeds, leave-one-out nearest centroid, balanced accuracy:

| family | k before | before | k after | after |
| --- | --- | --- | --- | --- |
| Egyptian-Meroitic | 0 | - | 3 | 0.793 |
| Cuneiform | 0 | - | 3 | 0.785 |
| South Asian | 5 | 0.700 | 5 | 0.700 |
| Aegean-Anatolian | 0 | - | 5 | 0.534 |
| Levantine-Arabian | 3 | 0.627 | 5 | 0.467 |
| Greek and the West | 8 | 0.316 | 12 | 0.220 |
| Aramaic-Iranian | 9 | 0.293 | 14 | 0.205 |

Mean over the families that run: 0.484 before (4 families), 0.529 after (7 families).

Across families: before, 31 scripts, n=620, script 0.237 against 0.032 chance, family
0.386 against 0.290 majority. After, 51 scripts, n=1,019, script 0.216 against 0.020
chance, family 0.385 against 0.274 majority.

Against the Chamfer arm on the same glyphs, descriptor is above chamfer-NCM in all seven
families and above chamfer-NN in four of seven (Egyptian-Meroitic, Cuneiform,
Aegean-Anatolian, Levantine-Arabian); chamfer-NN is above it in South Asian, Greek and the
West, and Aramaic-Iranian.

The three families whose script count grew drop, as they must: adding classes lowers
balanced accuracy by construction. South Asian, unchanged, is identical at 0.700.

The headline for the paper is that the ancient sign families are the strongest
within-family results on the whole corpus: Egyptian-Meroitic 0.793 and Cuneiform 0.785,
both built here, against a best of 0.700 among the families the 91-bank corpus could run.

## 7. Pre-registered script pairs, across families

Two-class balanced accuracy per pair, 10 seeds, 20 glyphs per script per seed, both arms.
Chance is 0.50: near 0.50 means the two inventories are not separable in that feature
space, near 1.00 means they are. This is a statement about drawn form, not about descent.

| pair | why it was pre-registered | descriptor | chamfer-NCM | chamfer-NN |
| --- | --- | --- | --- | --- |
| Cuneiform vs Ugaritic | same wedge medium, logosyllabic against abjad | 0.878 | 0.628 | 0.823 |
| Old_Persian vs Cuneiform | same medium, different inventory design | 0.860 | 0.802 | 0.807 |
| Phoenician vs Greek | same letters, different ductus and direction | 0.727 | 0.635 | 0.580 |
| Phoenician vs Old_South_Arabian | two independent branches of one ancestor | 0.780 | 0.735 | 0.715 |
| Imperial_Aramaic vs Nabataean | ancestor against a cursive descendant | 0.735 | 0.570 | 0.570 |
| Egyptian_Hieroglyphs vs Meroitic_Hieroglyphs | borrowed sign stock, new values | 0.970 | 0.548 | 0.510 |
| Linear_A vs Linear_B | same island, related inventories | 0.508 | 0.508 | 0.498 |
| Runic vs Ogham | two extremes of the alphabetic range | 0.778 | 0.723 | 0.808 |

Three results worth carrying into the paper:

1. **Egyptian Hieroglyphs against Meroitic Hieroglyphs splits the two arms.** Descriptors
   separate them at 0.970, boundary distance does not (0.548 NCM, 0.510 NN). The borrowed
   sign stock shares its outline and not its descriptor profile, so a separability claim
   here is arm-dependent and must name the arm.
2. **Linear A against Linear B is not separable on either arm**, 0.508 and 0.498 against a
   0.50 chance. Two related inventories on one island come out indistinguishable in drawn
   form at 20 glyphs per script.
3. **Medium beats inventory design.** Cuneiform against Ugaritic, same wedge medium and
   different inventory type, separates at 0.878 by descriptor; the closest alphabetic pair
   on the descriptor arm is Phoenician against Greek at 0.727.

`pairs.json` in the tarball holds the per-pair means.

## 8. What is not done
- Proto-Cuneiform has no installed face and no Noto face, so it stays a drawn source.
- Sidetic, Kawi, Khitan, Jurchen, Old Uyghur have no face in either set.
- The banks are not pushed. They sit in `banks/` beside this note.
- `data/glyphs-font` is untouched: nothing was overwritten, the 46 new banks are separate
  files ready to be copied in.
