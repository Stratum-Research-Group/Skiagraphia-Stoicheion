"""Descriptor arm on the ancient corpus, run on two script sets with the same code.

  before: the 31 ancient scripts that have a committed bank in data/glyphs-font
  after:  all 51 ancient scripts, with the 20 banks built on 25 December

Design as in temp/STATE-chamfer-2026-12-22.md: per family, per seed 0-9, each script with
8 or more glyphs contributes min(20, n) glyphs drawn by numpy.random.default_rng(seed)
without replacement; families need 3 or more such scripts; balanced accuracy = mean of
per-class recall; leave-one-out nearest centroid on descriptors standardised on the pooled
balanced set.

The descriptor implementation is new (the original died with its sandbox), so these
absolute values are not comparable to the delivered 0.525 table. The before/after delta is
internally valid because both sides use this one implementation.
"""
import sys, os, glob, json, collections
import numpy as np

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

sys.path.insert(0, str(OUT))
import descriptors as D

MARKS = {'Mn', 'Mc', 'Me'}
NAMES = {}
_p = None
for line in open(UNICODE_DATA, encoding='utf-8'):
    f = line.rstrip('\n').split(';')
    if len(f) < 3:
        continue
    cp = int(f[0], 16); nm, cat = f[1], f[2]
    if nm.endswith(', First>'):
        _p = (cp, cat, nm.split(',')[0]); continue
    if nm.endswith(', Last>') and _p:
        for c in range(_p[0], cp + 1):
            NAMES[c] = (_p[2], cat)
        _p = None; continue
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
CACHE = OUT / 'desc-cache'


def scripts():
    fam = json.load(open(FAMILIES))
    out = {}
    paths = sorted(glob.glob(str(BANKS / '*.npz')))
    for p in paths:      # committed ancient scripts first: the seed draws follow this order
        s = os.path.basename(p)[:-4]
        if s in fam and fam[s]['band'] == 'ancient':
            out[s] = (p, fam[s]['family'], 'committed')
    for p in paths:      # then the added banks
        s = os.path.basename(p)[:-4]
        if s not in out and s in NEW_FAMILY:
            out[s] = (p, NEW_FAMILY[s], 'new')
    return out


def extract(budget=95.0):
    os.makedirs(CACHE, exist_ok=True)
    import time
    t0 = time.time()
    done = 0
    for s, (p, family, origin) in scripts().items():
        out = os.path.join(CACHE, s + '.npz')
        if os.path.exists(out):
            continue
        if time.time() - t0 > budget:
            print('BUDGET'); return False
        z = np.load(p)
        cps = z['cp']
        keep = np.array([NAMES.get(int(c), ('', 'Cn'))[1] not in MARKS for c in cps])
        m = np.unpackbits(z['r'], axis=1)[:, :128 * 128].reshape(-1, 128, 128).astype(bool)
        X = []
        keepidx = []
        for i in np.nonzero(keep)[0]:
            v = D.describe(m[i])
            if v is None:
                continue
            X.append(v); keepidx.append(i)
        if not X:
            print(s, 'no descriptors'); continue
        np.savez_compressed(out, X=np.array(X), cp=cps[keepidx])
        done += 1
        print(f'{s:24s} {len(X):5d} {time.time()-t0:6.1f}s', flush=True)
    return True


def balanced_accuracy(y, p):
    return float(np.mean([(p[y == c] == c).mean() for c in np.unique(y)]))


def loo_nc(X, y):
    pred = np.empty_like(y)
    for i in range(len(y)):
        m = np.ones(len(y), bool); m[i] = False
        best, bd = None, np.inf
        for c in np.unique(y[m]):
            mu = X[m & (y == c)].mean(0)
            d = ((X[i] - mu) ** 2).sum()
            if d < bd:
                best, bd = c, d
        pred[i] = best
    return pred


def run(data, fams, seeds=range(10), per=20):
    res = collections.defaultdict(lambda: collections.defaultdict(list))
    for family, members in fams.items():
        ss = {s: len(data[s]) for s in members if len(data[s]) >= 8}
        if len(ss) < 3:
            continue
        for seed in seeds:
            rng = np.random.default_rng(seed)
            X, y = [], []
            for s, n in ss.items():
                k = min(per, n)
                for i in rng.choice(n, size=k, replace=False):
                    X.append(data[s][i]); y.append(s)
            X = np.array(X); y = np.array(y)
            X = (X - X.mean(0)) / (X.std(0) + 1e-12)
            pred = loo_nc(X, y)
            res[family]['acc'].append(balanced_accuracy(y, pred))
            res[family]['k'].append(len(ss)); res[family]['n'].append(len(y))
    return res


def run_across(data, fams, seeds=range(10), per=20):
    ss = {s: len(d) for s, d in data.items() if len(d) >= 8}
    out = collections.defaultdict(list)
    for seed in seeds:
        rng = np.random.default_rng(seed)
        X, y = [], []
        for s, n in ss.items():
            k = min(per, n)
            for i in rng.choice(n, size=k, replace=False):
                X.append(data[s][i]); y.append(s)
        X = np.array(X); y = np.array(y)
        X = (X - X.mean(0)) / (X.std(0) + 1e-12)
        pred = loo_nc(X, y)
        out['script'].append(balanced_accuracy(y, pred))
        fy = np.array([fams[s] for s in y])
        fp = np.array([fams[s] for s in pred])
        out['family'].append(balanced_accuracy(fy, fp))
        out['n'].append(len(y))
        vals, cnt = np.unique(fy, return_counts=True)
        out['majority'].append(float(cnt.max() / len(fy)))
        out['chance'].append(1.0 / len(ss))
    return out


def load_data():
    out = {}
    for s, (p, family, origin) in scripts().items():
        f = os.path.join(CACHE, s + '.npz')
        if os.path.exists(f):
            out[s] = np.load(f)['X']
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'extract':
        ok = extract()
        print('complete' if ok else 'more to do')
    else:
        data = load_data()
        fams = {s: scripts()[s][1] for s in data}
        before = {s: v for s, v in data.items() if scripts()[s][2] == 'committed'}
        print('scripts', len(data), 'before', len(before), flush=True)
        fam_b = collections.defaultdict(list); fam_a = collections.defaultdict(list)
        for s, f in fams.items():
            fam_a[f].append(s)
            if scripts()[s][2] == 'committed':
                fam_b[f].append(s)
        r_b = run(before, fam_b); r_a = run(data, fam_a)
        out = {'before': {}, 'after': {}}
        print('\nWITHIN FAMILY (descriptor, LOO nearest centroid)')
        print(f"{'family':28s} {'k_b':>4s} {'before':>7s} {'k_a':>4s} {'after':>7s}")
        for f in sorted(r_a, key=lambda x: -np.mean(r_a[x]['acc'])):
            b = np.mean(r_b[f]['acc']) if f in r_b else float('nan')
            out['after'][f] = dict(k=int(np.mean(r_a[f]['k'])), n=int(np.mean(r_a[f]['n'])),
                                   acc=float(np.mean(r_a[f]['acc'])), sd=float(np.std(r_a[f]['acc'])))
            if f in r_b:
                out['before'][f] = dict(k=int(np.mean(r_b[f]['k'])), n=int(np.mean(r_b[f]['n'])),
                                        acc=float(np.mean(r_b[f]['acc'])), sd=float(np.std(r_b[f]['sd'] if 'sd' in r_b[f] else r_b[f]['acc'])))
            print(f"{f:28s} {(out['before'][f]['k'] if f in out['before'] else 0):4d} {b:7.3f} "
                  f"{out['after'][f]['k']:4d} {out['after'][f]['acc']:7.3f}")
        a_b = run_across(before, fams); a_a = run_across(data, fams)
        for tag, r in (('before', a_b), ('after', a_a)):
            out[tag + '_across'] = {k: dict(mean=float(np.mean(v)), sd=float(np.std(v))) for k, v in r.items()}
            print(f"\nACROSS {tag}: script {np.mean(r['script']):.3f} (chance {np.mean(r['chance']):.3f}), "
                  f"family {np.mean(r['family']):.3f} (majority {np.mean(r['majority']):.3f}), n={int(np.mean(r['n']))}")
        json.dump(out, open(OUT / 'desc_arms.json', 'w'), indent=1)
