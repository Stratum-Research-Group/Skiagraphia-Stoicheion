"""Pre-registered script pairs from temp/instinct-notes-2026-12-21/families-and-coverage.txt.

Two-class balanced accuracy per pair, 10 seeds, 20 glyphs per script per seed.
Chance is 0.50: near 0.50 means the two inventories are not separable in that feature
space, near 1.00 means they are. This is a statement about drawn form, not about descent.
"""
import sys, os, json, glob
import numpy as np
from scipy.ndimage import distance_transform_edt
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

sys.path.insert(0, str(BENCH)); sys.path.insert(0, str(OUT))
import bench, descriptors as D

PAIRS=[('Cuneiform','Ugaritic','same wedge medium, logosyllabic against abjad'),
       ('Old_Persian','Cuneiform','same medium, different inventory design'),
       ('Phoenician','Greek','same letters, different ductus and direction'),
       ('Phoenician','Old_South_Arabian','two independent branches of one ancestor'),
       ('Imperial_Aramaic','Nabataean','ancestor against a cursive descendant'),
       ('Egyptian_Hieroglyphs','Meroitic_Hieroglyphs','borrowed sign stock, new values'),
       ('Linear_A','Linear_B','same island, related inventories'),
       ('Runic','Ogham','two extremes of the alphabetic range')]

def path_of(s):
    return str(BANKS / (s + '.npz'))

def masks(s):
    z=np.load(path_of(s))
    return np.unpackbits(z['r'],axis=1)[:,:128*128].reshape(-1,128,128).astype(bool)

def ba(y,p): return float(np.mean([(p[y==c]==c).mean() for c in np.unique(y)]))

rows=[]
for a,b,note in PAIRS:
    ma, mb = masks(a), masks(b)
    if len(ma)<8 or len(mb)<8:
        print(f'{a} vs {b}: SKIP'); continue
    acc={'desc':[], 'ncm':[], 'nn':[]}
    for seed in range(10):
        rng=np.random.default_rng(seed)
        ia=rng.choice(len(ma), size=min(20,len(ma)), replace=False)
        ib=rng.choice(len(mb), size=min(20,len(mb)), replace=False)
        ms=[ma[i] for i in ia]+[mb[i] for i in ib]
        y=np.array([0]*len(ia)+[1]*len(ib))
        X=np.array([D.describe(m) for m in ms])
        X=(X-X.mean(0))/(X.std(0)+1e-12)
        pred=np.empty(len(y),int)
        for i in range(len(y)):
            m=np.ones(len(y),bool); m[i]=False
            best,bd=None,np.inf
            for c in (0,1):
                mu=X[m&(y==c)].mean(0); d=((X[i]-mu)**2).sum()
                if d<bd: best,bd=c,d
            pred[i]=best
        acc['desc'].append(ba(y,pred))
        pts=np.stack([bench.points_of(m) for m in ms]); edts=[distance_transform_edt(~m) for m in ms]
        Dm=bench.chamfer_matrix(pts,edts,pts,edts)
        pn=np.empty(len(y),int)
        for i in range(len(y)):
            m=np.ones(len(y),bool); m[i]=False
            best,bd=None,np.inf
            for c in (0,1):
                d=Dm[i,m&(y==c)].mean()
                if d<bd: best,bd=c,d
            pn[i]=best
        acc['ncm'].append(ba(y,pn))
        pnn=np.empty(len(y),int)
        for i in range(len(y)):
            m=np.ones(len(y),bool); m[i]=False
            j=np.nonzero(m)[0][np.argmin(Dm[i,m])]
            pnn[i]=y[j]
        acc['nn'].append(ba(y,pnn))
    r=dict(a=a,b=b,note=note,desc=float(np.mean(acc['desc'])),ncm=float(np.mean(acc['ncm'])),
           nn=float(np.mean(acc['nn'])),desc_sd=float(np.std(acc['desc'])))
    rows.append(r)
    print(f"{a:22s} vs {b:22s} desc={r['desc']:.3f} ncm={r['ncm']:.3f} nn={r['nn']:.3f}", flush=True)
json.dump(rows, open(OUT / 'pairs.json','w'), indent=1)
