"""Descriptor and Chamfer arms on the ancient-script corpus.

Corpus: the banks in data/glyphs-font, restricted to scripts first attested before
500 CE.

Design copied from temp/STATE-chamfer-2026-12-22.md so the numbers are comparable:
per family, for each seed 0-9, each script with at least 8 glyphs contributes min(20, n)
glyphs drawn by numpy.random.default_rng(seed).choice without replacement; families need
at least 3 such scripts; balanced accuracy = mean of per-class recall; leave-one-out.

    python3 run_arms.py within   -> within-family, both arms, per ancient family
    python3 run_arms.py across   -> across families, pooled ancient set
"""
import sys, os, json, glob, collections
import numpy as np
from scipy.ndimage import distance_transform_edt, binary_erosion

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]      # repo root
BANKS = ROOT / 'data' / 'glyphs-font'          # glyph banks, packed 128 px masks
FONTS = BANKS / 'fonts'                        # fonts vendored for banks with no OS face
OUT = ROOT / 'data' / 'ancient-banks'          # this directory: scripts and result JSONs
BENCH = ROOT / 'temp' / 'bench'                # bench.py: points_of, chamfer_matrix
UCD = ROOT / 'data' / 'ucd'                    # Scripts.txt and UnicodeData.txt, 18.0.0
SCRIPTS_TXT = str(UCD / 'Scripts.txt')
UNICODE_DATA = str(UCD / 'UnicodeData.txt')
FAMILIES = ROOT / 'temp' / 'families91.json'   # script -> family, band

sys.path.insert(0, str(BENCH))
import bench

MARKS = {'Mn', 'Mc', 'Me'}
NAMES = {}
_prev = None
for line in open(UNICODE_DATA, encoding='utf-8'):
    f = line.rstrip('\n').split(';')
    if len(f) < 3:
        continue
    cp = int(f[0], 16); nm, cat = f[1], f[2]
    if nm.endswith(', First>'):
        _prev = (cp, cat, nm.split(',')[0]); continue
    if nm.endswith(', Last>') and _prev:
        for c in range(_prev[0], cp + 1):
            NAMES[c] = (_prev[2], cat)
        _prev = None; continue
    NAMES[cp] = (nm, cat)

NEW_FAMILY = {
    'Egyptian_Hieroglyphs': 'Egyptian-Meroitic', 'Meroitic_Cursive': 'Egyptian-Meroitic',
    'Meroitic_Hieroglyphs': 'Egyptian-Meroitic',
    'Cuneiform': 'Cuneiform', 'Old_Persian': 'Cuneiform',
    'Linear_A': 'Aegean-Anatolian', 'Linear_B': 'Aegean-Anatolian',
    'Anatolian_Hieroglyphs': 'Aegean-Anatolian', 'Cypro_Minoan': 'Aegean-Anatolian',
    'Old_South_Arabian': 'Levantine-Arabian', 'Old_North_Arabian': 'Levantine-Arabian',
    'Imperial_Aramaic': 'Aramaic-Iranian', 'Inscriptional_Pahlavi': 'Aramaic-Iranian',
    'Inscriptional_Parthian': 'Aramaic-Iranian', 'Old_Sogdian': 'Aramaic-Iranian',
    'Chorasmian': 'Aramaic-Iranian',
    'Greek': 'Greek and the West', 'Latin': 'Greek and the West',
    'Old_Italic': 'Greek and the West', 'Caucasian_Albanian': 'Greek and the West',
}


def load():
    """script -> (masks bool (n,128,128), cps, family) for the ancient cut."""
    fam = json.load(open(FAMILIES))
    banks = {}
    paths = sorted(glob.glob(str(BANKS / '*.npz')))
    for p in paths:      # committed ancient scripts first: the seed draws follow this order
        s = os.path.basename(p)[:-4]
        if s in fam and fam[s]['band'] == 'ancient':
            banks[s] = (p, fam[s]['family'])
    for p in paths:      # then the added banks
        s = os.path.basename(p)[:-4]
        if s not in banks and s in NEW_FAMILY:
            banks[s] = (p, NEW_FAMILY[s])
    out = {}
    for s, (p, family) in banks.items():
        z = np.load(p)
        cps = z['cp']
        keep = np.array([NAMES.get(int(c), ('', 'Cn'))[1] not in MARKS for c in cps])
        m = np.unpackbits(z['r'], axis=1)[:, :128 * 128].reshape(-1, 128, 128).astype(bool)
        m = m[keep]; cps = cps[keep]
        if len(cps):
            out[s] = dict(masks=m, cps=cps, family=family)
    return out


def balanced_accuracy(y_true, y_pred):
    recalls = []
    for c in np.unique(y_true):
        sel = y_true == c
        recalls.append((y_pred[sel] == c).mean())
    return float(np.mean(recalls))


def chamfer_dist(pa, edts_a, pb, edts_b):
    return bench.chamfer_matrix(pa, edts_a, pb, edts_b)


def chamfer_predict(idx, labels, D, rule):
    """Leave-one-out prediction for every glyph in idx (indices into D)."""
    pred = np.empty(len(idx), dtype=labels.dtype)
    for n, i in enumerate(idx):
        others = idx != i
        lab = labels[others]
        if rule == 'ncm':
            best, bestd = None, np.inf
            for c in np.unique(lab):
                d = D[i, idx[others & (labels == c)]].mean()
                if d < bestd:
                    best, bestd = c, d
            pred[n] = best
        else:
            j = idx[others][np.argmin(D[i, idx[others]])]
            pred[n] = labels[list(idx[others]).index(j)]
    return pred


def pick(scripts, seed, per=20):
    """scripts: dict name -> n_glyphs. Returns list of (script, glyph index array)."""
    rng = np.random.default_rng(seed)
    out = []
    for s, n in scripts.items():
        k = min(per, n)
        out.append((s, rng.choice(n, size=k, replace=False)))
    return out


def chamfer_within(data, families, seeds=range(10), per=20):
    res = collections.defaultdict(lambda: collections.defaultdict(list))
    for family, members in families.items():
        scripts = {s: len(data[s]['cps']) for s in members if len(data[s]['cps']) >= 8}
        if len(scripts) < 3:
            continue
        for seed in seeds:
            rows = []
            for s, idx in pick(scripts, seed, per):
                for i in idx:
                    rows.append((s, data[s]['masks'][i]))
            labels = np.array([r[0] for r in rows])
            pts = np.stack([bench.points_of(r[1]) for r in rows])
            edts = [distance_transform_edt(~r[1]) for r in rows]
            D = chamfer_dist(pts, edts, pts, edts)
            idx = np.arange(len(rows))
            for rule in ('ncm', 'nn'):
                pred = chamfer_predict(idx, labels, D, rule)
                res[family][rule].append(balanced_accuracy(labels, pred))
            res[family]['n'].append(len(rows))
            res[family]['k'].append(len(scripts))
    return res


def chamfer_across(data, seeds=range(10), per=20):
    scripts = {s: len(d['cps']) for s, d in data.items() if len(d['cps']) >= 8}
    fams = {s: data[s]['family'] for s in scripts}
    out = collections.defaultdict(list)
    for seed in seeds:
        rows = []
        for s, idx in pick(scripts, seed, per):
            for i in idx:
                rows.append((s, data[s]['masks'][i]))
        labels = np.array([r[0] for r in rows])
        flabels = np.array([fams[r[0]] for r in rows])
        pts = np.stack([bench.points_of(r[1]) for r in rows])
        edts = [distance_transform_edt(~r[1]) for r in rows]
        D = chamfer_dist(pts, edts, pts, edts)
        idx = np.arange(len(rows))
        for rule in ('ncm', 'nn'):
            pred = chamfer_predict(idx, labels, D, rule)
            out['script_' + rule].append(balanced_accuracy(labels, pred))
            # family level: map script prediction to its family
            fpred = np.array([fams[p] for p in pred])
            out['family_' + rule].append(balanced_accuracy(flabels, fpred))
        out['n'].append(len(rows))
        out['chance_script'].append(1.0 / len(scripts))
        vals, counts = np.unique(flabels, return_counts=True)
        out['majority_family'].append(float(counts.max() / len(flabels)))
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    data = load()
    fams = collections.defaultdict(list)
    for s, d in data.items():
        fams[d['family']].append(s)
    print('scripts', len(data), 'glyphs', sum(len(d['cps']) for d in data.values()), flush=True)
    print('families', {k: len(v) for k, v in sorted(fams.items())}, flush=True)
    if mode == 'within':
        res = chamfer_within(data, fams)
        out = {}
        for family, v in res.items():
            out[family] = dict(k=int(np.mean(v['k'])), n=int(np.mean(v['n'])),
                               ncm=float(np.mean(v['ncm'])), ncm_sd=float(np.std(v['ncm'])),
                               nn=float(np.mean(v['nn'])), nn_sd=float(np.std(v['nn'])))
            print(f"{family:28s} k={out[family]['k']:2d} n={out[family]['n']:4d} "
                  f"ncm={out[family]['ncm']:.3f} nn={out[family]['nn']:.3f}", flush=True)
        json.dump(out, open(OUT / 'within_chamfer_ancient.json', 'w'), indent=1)
    else:
        res = chamfer_across(data)
        out = {k: dict(mean=float(np.mean(v)), sd=float(np.std(v))) for k, v in res.items()}
        json.dump(out, open(OUT / 'across_chamfer_ancient.json', 'w'), indent=1)
        for k, v in out.items():
            print(f'{k:16s} {v["mean"]:.3f} (sd {v["sd"]:.3f})', flush=True)
