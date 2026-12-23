# Object-fit gates, recomputed from the stored run numbers

Written 23 December 2026 against Skiagraphia-Stoicheion main 648afd8b. Nothing was re-run:
every input below is a number already stored in `working/object-fit/*.json`.

## Thresholds, taken from PROTOCOL.md section 2, not from the script

G3 global recovery passes only if the objective is at or below **0.10 x the shadow floor**
and top-1 is **27/27**. G4 fitted-null separation passes only if **z <= -2.0**, the object
beats every fitted null, and there are at least **19 nulls** so that the smallest attainable
p is 1/20. G1 and G2 are machinery and local-recovery checks that these fit files do not
contain; G5 needs three seeds and these are all seed 0.

## Recomputed, per stored run

| budget | nfev | objective | floor | ratio | top-1 | G3 floor | G3 top-1 | **G3** | nulls | **G4** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 40 | 152 | 2.479 | 6.584 | **0.377** | 0/27 | fail | fail | **fail** | 1 | **unevaluable** |
| 152 | 228 | 2.333 | 6.584 | **0.354** | 25/27 | fail | fail | **fail** | 3 | **unevaluable** |
| 800 | 836 | 2.333 | 6.584 | **0.354** | 25/27 | fail | fail | **fail** | 0 | **unevaluable** |
| 1400 | 1444 | 1.776 | 6.584 | **0.270** | 27/27 | fail | pass | **fail** | 0 | **unevaluable** |

## What the gates say, in words

- **G3 fails at every stored budget.** The best run, 1400 evaluations, sits at 0.270 of the
  floor, which is 2.7 times the 0.10 the protocol requires. It does reach 27/27, so it fails
  on the objective alone, not on the assignment.
- **G4 cannot be evaluated on any stored run.** The null counts are 1, 3, 0 and 0. PROTOCOL
  requires 19. The b152 run stores a z of +12.12 under the old script's inverted formula
  `(null_mean - obj) / sd`; under PROTOCOL.md's convention `(obj - null_mean) / sd`, that
  is **-12.12** (it beats all three nulls), so G4 is unevaluable solely because K = 3 < 19.
  The b40 run stores z as NaN.
- **Every stored `z` on `main` uses the old inverted `(null_mean - obj) / sd` convention**
  and must be recomputed under `(obj - null_mean) / sd`, not read directly.
- **There is no real-arm run in the repository.** All four files are `mode: synthetic`,
  `seed: 0`. So there is no per-gate result for the real arm to report, and the paper-facing
  claim has no artifact behind it here.
- **The stored gates blocks disagree with PROTOCOL.md.** They label the separation test G2
  (PROTOCOL calls it G4), use 0.95 for the top-1 threshold (PROTOCOL: 27/27) and 0.5 of the
  floor for the objective (PROTOCOL: 0.10). `temp/bench/fit_object.py` at 648afd8b hardcodes
  those two numbers at lines 194-196 and does not read PROTOCOL.md, so a run made with the
  current script would write the same wrong block again.

## The block each JSON should carry

Replacing the existing `gates` value, one per file:

`fit_object-synthetic-b40-s0.json`:
```json
{
 "thresholds_source": "working/object-fit/PROTOCOL.md section 2: G3 at or below 0.10 x the shadow floor with top-1 = 27/27; G4 z <= -2.0 with K >= 19 nulls",
 "G3_floor_ratio": 0.3765,
 "G3_floor_max": 0.1,
 "G3_floor_pass": false,
 "G3_top1": "0/27",
 "G3_top1_required": "27/27",
 "G3_top1_pass": false,
 "G3_pass": false,
 "G4_nulls": 1,
 "G4_nulls_required": 19,
 "G4_z": NaN,
 "G4_z_max": -2.0,
 "G4_beats_all_nulls": true,
 "G4_state": "unevaluable",
 "G4_pass": null,
 "G1_measured_here": false,
 "G2_measured_here": false,
 "G5_measured_here": false
}
```

`fit_object-synthetic-b152-s0.json`:
```json
{
 "thresholds_source": "working/object-fit/PROTOCOL.md section 2: G3 at or below 0.10 x the shadow floor with top-1 = 27/27; G4 z <= -2.0 with K >= 19 nulls",
 "G3_floor_ratio": 0.3544,
 "G3_floor_max": 0.1,
 "G3_floor_pass": false,
 "G3_top1": "25/27",
 "G3_top1_required": "27/27",
 "G3_top1_pass": false,
 "G3_pass": false,
 "G4_nulls": 3,
 "G4_nulls_required": 19,
 "G4_z": -12.123720553414312,
 "G4_z_convention": "(object - null_mean) / null_sd (negative is better; matches PROTOCOL.md G4)",
 "G4_z_max": -2.0,
 "G4_beats_all_nulls": true,
 "G4_state": "unevaluable",
 "G4_pass": null,
 "G1_measured_here": false,
 "G2_measured_here": false,
 "G5_measured_here": false
}
```

`fit_object-synthetic-b800-s0.json`:
```json
{
 "thresholds_source": "working/object-fit/PROTOCOL.md section 2: G3 at or below 0.10 x the shadow floor with top-1 = 27/27; G4 z <= -2.0 with K >= 19 nulls",
 "G3_floor_ratio": 0.3544,
 "G3_floor_max": 0.1,
 "G3_floor_pass": false,
 "G3_top1": "25/27",
 "G3_top1_required": "27/27",
 "G3_top1_pass": false,
 "G3_pass": false,
 "G4_nulls": 0,
 "G4_nulls_required": 19,
 "G4_z": null,
 "G4_z_max": -2.0,
 "G4_beats_all_nulls": false,
 "G4_state": "unevaluable",
 "G4_pass": null,
 "G1_measured_here": false,
 "G2_measured_here": false,
 "G5_measured_here": false
}
```

`fit_object-synthetic-b1400-s0.json`:
```json
{
 "thresholds_source": "working/object-fit/PROTOCOL.md section 2: G3 at or below 0.10 x the shadow floor with top-1 = 27/27; G4 z <= -2.0 with K >= 19 nulls",
 "G3_floor_ratio": 0.2698,
 "G3_floor_max": 0.1,
 "G3_floor_pass": false,
 "G3_top1": "27/27",
 "G3_top1_required": "27/27",
 "G3_top1_pass": true,
 "G3_pass": false,
 "G4_nulls": 0,
 "G4_nulls_required": 19,
 "G4_z": null,
 "G4_z_max": -2.0,
 "G4_beats_all_nulls": false,
 "G4_state": "unevaluable",
 "G4_pass": null,
 "G1_measured_here": false,
 "G2_measured_here": false,
 "G5_measured_here": false
}
```

## What does not reconcile, and why this is not committed into the JSONs

The instruction named three artifacts whose rows sit at 0.270, 0.134 and 0.125. At 648afd8b
there are four run files, their ratios are 0.377, 0.354, 0.354 and 0.270, and the numbers
0.134 and 0.125 appear nowhere in the tree: not in PROTOCOL.md, not in the run files, not in
temp/object-arms.md, temp/null-checks.md or temp/measure-diagnosis.md. Those two rows belong
to runs that exist only outside this repository, most likely the 3000, 10000 and 30000
calibration budgets PROTOCOL.md section 4 asks for, which have not been pushed.

So the gates were recomputed for the artifacts that do exist, and written here rather than
into the four JSONs: the three files named are not these four, and rewriting another arm's
run records from a different set of numbers is how a mismatch like this gets buried.
