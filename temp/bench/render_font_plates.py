"""Fit, score and draw one font-built script: bank -> object fit -> shadows -> plates.

Unlike the five recovered scripts, everything here comes from one fit, so the numbers printed on
the plates and the pictures on them are the same run. No committed figure is involved.

    python3 render_font_plates.py Greek /tmp/greek.npz /tmp/fontplates/greek
"""
import os, sys, json, csv, hashlib, argparse
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench, fit, audit
import render_print as RP

ROOT = '/tmp/skia-clone'

def run(script, bank, outdir, budget=900):
    os.makedirs(outdir, exist_ok=True)
    os.makedirs(f'{ROOT}/data/glyphs', exist_ok=True)
    staged = f'{ROOT}/data/glyphs/{script}.npz'
    if os.path.abspath(bank) != os.path.abspath(staged):
        open(staged, 'wb').write(open(bank, 'rb').read())
    os.chdir(os.path.join(ROOT, 'temp'))
    frames = bench.orientations()
    g = fit.glyph_set(f'../data/glyphs/{script}.npz')
    print(f'{script}: {len(g)} glyphs', flush=True)
    th, obj, nfev = fit.run(script, budget=budget)
    np.save(f'{outdir}/{script.lower()}_theta.npy', th)
    sm, sp = fit.shadows(th, bench.RES_SCORE, frames)
    se = [distance_transform_edt(~m).astype(np.float32) for m in sm]
    gp, ge = fit.prep(g, bench.RES_SCORE)
    D = bench.chamfer_matrix(gp, ge, sp, se)
    # One-to-one assignment is only defined when the letters are no more numerous than the 27
    # orientations. Above that, each letter takes its own nearest shadow and the rank is 1 by
    # construction, which the plates state instead of pretending to a matching.
    if len(g) <= len(frames):
        r, c = linear_sum_assignment(D); assigned = dict(zip(c, r))
    else:
        assigned = {i: int(np.argmin(D[:, i])) for i in range(len(g))}
    print(f'{script}: fit obj={obj:.4f} nfev={nfev}', flush=True)
    rows = []
    for i, (cp, m) in enumerate(g):
        d = D[:, i]; a = assigned[i]; rank = int(np.where(np.argsort(d) == a)[0][0]) + 1
        if len(g) > len(frames): rank = 1
        p = RP._outline(m); s, L, _ = audit.longest_run(p)
        ma = audit.ablate(m, s, L, p[:, ::-1])
        Da = bench.chamfer_matrix(np.array([bench.points_of(ma)]),
                                  [distance_transform_edt(~ma).astype(np.float32)], sp, se)[:, 0]
        rank_a = int(np.where(np.argsort(Da) == a)[0][0]) + 1
        row = dict(cp=int(cp), char=chr(cp), assigned=int(a), distance=float(d[a]), rank=int(rank),
                   dist_ablated=float(Da[a]), rank_ablated=int(rank_a),
                   cover=float(L/len(p)), run_pts=int(L), ink_removed=float(1-ma.sum()/m.sum()))
        base = f'{outdir}/{cp:04X}'
        RP.plate_basic(m, sm[a], a, cp, script, base+'_basic.png')
        RP.plate_shadow(sm[a], a, float(d[a]), cp, script, base+'_shadow.png')
        RP.plate_advanced(m, sm[a], cp, script, row, base+'_advanced.png')
        json.dump(row, open(base+'_meta.json', 'w'), indent=1)
        rows.append(row)
        if (i+1) % 25 == 0: print(f'  {i+1}/{len(g)}', flush=True)
    with open(f'{outdir}/metrics.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    man = []
    for fn in sorted(os.listdir(outdir)):
        pth = os.path.join(outdir, fn)
        if os.path.isfile(pth):
            man.append(f'{hashlib.sha256(open(pth,"rb").read()).hexdigest()}  {fn}')
    open(f'{outdir}/MANIFEST.sha256', 'w').write('\n'.join(man)+'\n')
    print(f'{script}: {len(rows)} glyphs drawn, fit obj {obj:.4f}', flush=True)
    return rows

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('script'); ap.add_argument('bank'); ap.add_argument('outdir')
    ap.add_argument('--budget', type=int, default=900)
    a = ap.parse_args()
    run(a.script, a.bank, a.outdir, budget=a.budget)
