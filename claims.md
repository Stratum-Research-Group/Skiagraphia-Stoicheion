# Claims register

Every number in the paper, with the run file that produced it and its status.

**Status values**

- **measured**: read from the named run file.
- **projected**: named as future work in the paper, not yet run. No number is quoted for
  these.
- **superseded**: reported in an earlier pass, withdrawn or replaced. Kept here so the
  paper's corrections can be checked against what they replaced.

Read against the run files, not against the paper.

## Abstract and section 5: the matched-budget result

| claim | value | run file | status |
|---|---|---|---|
| object top-1, 8 seeds, mean | 0.426 | `runs/b3000/verdict.json` | measured |
| object sd | 0.100 | `runs/b3000/verdict.json` | measured |
| object range | 0.318 to 0.636 | `runs/b3000/verdict.json` | measured |
| object seed values, all eight | 0.318, 0.364, 0.364, 0.409, 0.409, 0.409, 0.500, 0.636 | `runs/b3000/state.json` | measured |
| null top-1, 28 draws, mean | 0.359 | `runs/b3000/verdict.json` | measured |
| null sd | 0.086 | `runs/b3000/verdict.json` | measured |
| null range | 0.227 to 0.500 | `runs/b3000/verdict.json` | measured |
| null median | 0.364 | `runs/b3000/verdict.json` | measured |
| null p95 and p99 | 0.500 | `runs/b3000/verdict.json` | measured |
| gap, object minus null | 0.067 | `runs/b3000/verdict.json` | measured |
| gap in null sd | 0.78 | `runs/b3000/verdict.json` | measured |
| permutation p, one-sided | 0.046 (20,000 relabellings) | `runs/b3000/verdict.json` | measured |
| null draws at or above object mean | 6 of 28 | `runs/b3000/verdict.json` | measured |
| object at 900, single draw | 0.227 | `runs/paper_tests/state.json` t4_900 | measured, single draw |
| null at 900, mean over 28 draws | 0.347 | `runs/val01/state.json` arm_B_null | measured |
| budget curve, objective | 0.2325, 0.1661, 0.1661, 0.1590, 0.157 | `runs/paper_tests/state.json` t4_* and `runs/b3000/state.json` obj_0 | measured |

## Section 3: method constants

| claim | value | run file | status |
|---|---|---|---|
| unconstrained argmin collapse | 0.773 using 11 of 27 positions | `runs/paper_tests/state.json` | measured, single draw |
| rotation changes distance by | 0.216 at 30 degrees | metric self-test | measured |
| mirror changes distance by | 0.149 | metric self-test | measured |
| self-distance | 0.000 | metric self-test | measured |
| correspondence cost | log2(27) = 4.75 bits per letter, 104.6 bits for 22 letters | arithmetic | measured, arithmetic |

## Section 6.1: degrees of freedom

| claim | value | run file | status |
|---|---|---|---|
| 22 positions fixed | top-1 0.273, 22 distinct orientations | `runs/paper_tests/state.json` t2 | measured |
| 0 positions fixed | top-1 0.636, 12 distinct orientations | `runs/paper_tests/state.json` t2 | measured |

## Section 6.2: inventory size

| claim | value | run file | status |
|---|---|---|---|
| score against banks of different size | n=22 0.153, n=24 0.128, n=25 0.125, n=26 0.121, n=27 0.111 | `runs/paper_tests/state.json` t3 | measured |

## Section 6.3: curvature, paired

| claim | value | run file | status |
|---|---|---|---|
| means across four curvature levels | 0.330, 0.307, 0.330, 0.261 | `runs/manip_paired/summary.json` | measured |
| Friedman chi-square, p | 2.818, 0.421 | `runs/manip_paired/summary.json` | measured |
| earlier unpaired curvature run | withdrawn, seed confound | `runs/manip/state.json` | superseded |

## Section 6.4: thinness, paired

| claim | value | run file | status |
|---|---|---|---|
| means across four thickness levels | 0.250, 0.261, 0.284, 0.261 | `runs/thinness/summary.json` | measured |
| Friedman chi-square, p | 0.088, 0.993 | `runs/thinness/summary.json` | measured |
| Spearman against achieved thinness | rho -0.046, p 0.866 | `runs/thinness/summary.json` | measured |
| Phoenician by level | 0.455, 0.273, 0.182, 0.409 | `runs/thinness/summary.json` | measured, four draws per cell |

## Section 6.5: the metric boundary

Every number in this section comes from the boundary sweep, one fit per glyph at 900
evaluations. Panel examples (0.087, 0.125, 0.122) are distances read from the contact
sheets.

| claim | value | run file | status |
|---|---|---|---|
| sweep size | 3,783 glyphs, 145 scripts | `runs/metric_boundary/summary.json` | measured |
| high cover band | 1,309 glyphs, matched rate 0.261, real minus scrambled +0.069 | `runs/metric_boundary/summary.json` | measured |
| rest | 2,474 glyphs, matched rate 0.182, real minus scrambled +0.050 | `runs/metric_boundary/summary.json` | measured |
| difference between bands | 0.079 | `runs/metric_boundary/summary.json` | measured |
| permutation p | below 1e-5, 20,000 relabellings | `runs/metric_boundary/summary.json` | measured |
| bootstrap 95 per cent interval | [0.052, 0.109] | `runs/metric_boundary/summary.json` | measured |
| correlation of cover fraction with matched indicator | +0.129 | `runs/metric_boundary/summary.json` | measured |
| correlation of cover fraction with distance | +0.023 | `runs/metric_boundary/summary.json` | measured |
| real assignment over all glyphs | 0.183 | `runs/metric_boundary/summary.json` | measured |
| scrambled assignment over all glyphs | 0.240 | `runs/metric_boundary/summary.json` | measured |
| real beats shuffle on | 70.9 per cent of individual glyphs | `runs/metric_boundary/summary.json` | measured |
| corner count against matched indicator | -0.120 | `runs/metric_boundary/summary.json` | measured |
| three-band split by corner count | 0.21, 0.21, 0.22 | `runs/metric_boundary/summary.json` | measured |
| pilot, straight-cover split | 0.254 against 0.196, p 0.11, 402 glyphs | `runs/metric_boundary/summary.json` | measured |
| scripts showing the effect | 88 of 145 | `runs/metric_boundary/summary.json` | measured |

## Section 6.6: null decomposition

Carried from draft 1 and not re-read in the final pass. The values are unchanged between
the drafts; the run files are named below.

| claim | value | run file | status |
|---|---|---|---|
| fitted, permuted, foreign null | 0.369, 0.046, 0.142, n = 8 | `runs/paper_tests/state.json` t1_0 to t1_7 | measured, carried from draft 1 |
| Wilcoxon, fitted against permuted and against foreign | p 0.0078 for both | `runs/paper_tests/state.json` t1_0 to t1_7 | measured, carried from draft 1 |

## Section 7: the alphabetic sweep

| claim | value | run file | status |
|---|---|---|---|
| groups enumerated, alphabetic, covered | 153, 114, 106 | `runs/scripts_enum/scripts.json` | measured |
| high and low scorers, single draw each | Ogham 0.038, Runic 0.370, Gothic 0.333, Avestan 0.333, Glagolitic 0.259, Armenian 0.222, Brahmi 0.222, Coptic 0.222 | `runs/more_scripts/state.json` | measured, single draw |
| Hebrew | 0.148 at N=27; 0.136 at N=22 with finals stripped | `runs/val01/state.json` arms.hebrew, arms.hebrew22 | measured, single draw |
| Old South Arabian | 0.111, lowest of the group | `runs/val01/state.json` arms.old_south_arabian | measured, single draw |
| Unicode census | assigned 283,440; glyph-bearing 143,679; excluded 139,761 | `runs/unicode/counts.json` | measured |
| per-script split | not available: unicodedata has no script property | - | not measured |
| cost | 3.4 s per glyph per draw, 489,000 s, 5.7 core-days | `runs/b3000/state.json` (74 s / 22 glyphs) | measured, arithmetic |

## Section 8: the bench's gates

| claim | value | run file | status |
|---|---|---|---|
| null against the random-curve bank | 0.292, chance 0.037 | `runs/paper_tests/state.json`, gate calibration | measured, carried from draft 1 |
| null against Phoenician at 900 | 0.347, chance 0.037 | `runs/val01/state.json` arm_B_null | measured |
| power at the pre-registered effect size | 0.58 at N=22, 0.56 at N=44 | power simulation | measured |
| optimiser recovers generating objective | 0.1565 against 0.1570 | `runs/paper_tests/state.json` | measured |
| optimiser recovers generating correspondence | 44 per cent of the time | `runs/paper_tests/state.json` | measured |
| N scored against score | rho -0.56, p 0.025 | `runs/paper_tests/state.json` | measured |

## Section 9: gaps

| claim | value | run file | status |
|---|---|---|---|
| letterforms from fonts, not plate tracings | deviation D1 | `Skiagraphia-Stoicheion-deviations.md` D1 | statement, not a number |
| published letter-to-position table not recovered | deviation | `Skiagraphia-Stoicheion-deviations.md` | statement, not a number |
| resolution 128 only, 512 not run | - | - | statement, not a number |
| single fold | - | - | statement, not a number |

## Figures

| claim | value | run file | status |
|---|---|---|---|
| figure 1, 27 projections | silhouette, perspective, 27 positions | `figures/fig1-shadows-27-orientations.png` | measured, visual |
| figure 2, object against random tube | 0.227 against 0.682, one draw each at 900 | `runs/val01/state.json` | measured, single draw |
| figure 3, eight sets at N=22 | 0.591, 0.455, 0.409, 0.409, 0.364, 0.227, 0.227, 0.136 | `runs/val01/state.json` per-set arms | measured, single draw each |
| figure 4, Phoenician matches | four rank-1 and four worst ranks | `runs/val01/state.json` | measured, visual |
| figure 5, projection operation | magnification 1.52x | `figures/fig5-projection-operation.png` | measured, visual |
| figure 6, the object | K = 19 at m = 3 | `figures/fig6-object.png` | measured, visual |
| figure 6 core-curve check | residual mean -0.0018, sd 0.0121, no angular term (R2 0.020) | `runs/diag/core_check.json` | measured |


## Independent reconstruction, not the paper's runs

These come from a reconstruction built for this purpose, described in section 9, and they are
not measurements from the runs behind the rest of this table. They are quoted in the paper as
the reason the object-side question is left open.

| claim | value | source | status |
|---|---|---|---|
| assigned shadow against 150 random objects of the same family, hand-built object | mean z -0.90 | reconstruction, `temp/` in the repository | measured, separate construction |
| the same, refit against the evaluation measure | mean z -1.09 | reconstruction, `temp/` in the repository | measured, separate construction |
| the same under a paired null drawing one shadow per comparison | -0.90 and -1.09, same sign | reconstruction | measured, separate construction |
| the same under the turning function | same sign, larger | reconstruction | measured, separate construction |

## Superseded

| claim | value | status |
|---|---|---|
| object at 3000 as a single fit (draft 1) | 0.636 | superseded: the highest of eight seeds; the mean is 0.426 |
| null mean and sd (draft 1) | 0.347, 0.095 | superseded by 0.359, 0.086 at the 3000-evaluation budget |
| unpaired curvature manipulation (draft 1) | monotone rise | superseded: seeds were functions of the level |

## Projected, not run

No number is quoted in the paper for any of these, and none may be until it is run.

Per-script seed spreads; the 106-script sweep's own seed spread; T1 scrambled-vortex null;
T3 object-class nulls; edge and orthographic arms; secondary shape metrics; a third fold
and a second disjoint split; scoring at 512; per-set label permutation; the projectability
sweep; the generated alphabet.
