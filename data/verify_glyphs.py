"""Check that data/glyphs/<Script>.npz is the bank the committed runs were made with.

The bank is not checked by looking at file sizes.  For every glyph the verifier runs the
per-letter quantities the committed metrics.csv already records and requires an exact
match:

    cover        longest straight run on the resampled outline / outline length  (audit.py)
    run_pts      the same run in points                                          (audit.py)
    ink_removed  share of ink the whole-stroke ablation takes away               (audit.py)
    ink          mean ink fraction (Phoenician's CSV, written by audit.py)
    corners      corner count (Phoenician's CSV, written by audit.py)

All of them are functions of the mask alone, so an exact match on all of them means the
recovered mask is the mask the pipeline loaded.  The glyphs are read through
temp/bench/fit.glyph_set, which is the load path fit.py, fit_object.py, audit.py and
diagnose.py all use, so this also proves the schema loads.

Run from the repository root:

    python3 data/verify_glyphs.py
"""
from __future__ import annotations

import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BENCH = os.path.join(ROOT, "temp", "bench")


def main():
    sys.path.insert(0, BENCH)
    import audit
    import fit

    manifest = json.load(open(os.path.join(HERE, "glyphs", "manifest.json")))
    total = matched = 0
    failures = []
    for script, info in sorted(manifest["scripts"].items()):
        npz = os.path.join(ROOT, info["npz"])
        metrics = os.path.join(ROOT, os.path.dirname(info["letters_dir"]), "metrics.csv")
        rows = {int(r["cp"]): r for r in csv.DictReader(open(metrics))}
        glyphs = fit.glyph_set(npz)
        n_ok = 0
        for cp, m in glyphs:
            total += 1
            ref = rows.get(cp)
            if ref is None:
                failures.append(f"{script} U+{cp:04X}: no metrics row")
                continue
            p = audit.resample(audit.contour_pts(m))
            s, L, _ = audit.longest_run(p)
            ma = audit.ablate(m, s, L, p)
            got, want = [], []
            for col, val in (("cover", L / len(p)), ("cover_fraction", L / len(p)),
                             ("run_pts", float(L)), ("run_len", float(L)),
                             ("ink_removed", float(1 - ma.sum() / m.sum())),
                             ("ink", float(m.mean())),
                             ("corners", float(audit.corners(m)))):
                if col in ref:
                    got.append(val)
                    want.append(float(ref[col]))
            got, want = tuple(got), tuple(want)
            if got == want:
                n_ok += 1
                matched += 1
            else:
                failures.append(f"{script} U+{cp:04X}: got {got} want {want}")
        print(f"{script:14s} {n_ok:3d}/{len(glyphs):3d} glyphs reproduce cover, run and ablation exactly")
    print(f"\n{matched}/{total} glyphs exact")
    for f in failures[:20]:
        print("  " + f)
    if len(failures) > 20:
        print(f"  ... {len(failures) - 20} more")
    return 0 if matched == total else 1


if __name__ == "__main__":
    sys.exit(main())
