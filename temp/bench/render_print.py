"""Print plates per glyph, drawn from the committed per-letter figures.

Source of truth, in order:
  glyph mask   data/glyphs/<Script>.npz  (the bank, itself recovered from panel 1)
  shadow mask  panel 2 of the committed per-letter basic figure
  numbers      <script>/metrics.csv      (the run that produced the paper's numbers)
No refit happens here: the object theta arrays were never tracked, and a refit on the
recovered masks moves the ranks (U+10900 goes from rank 9 to rank 20), so the plates carry
the committed numbers and the committed shadow, not a new fit.
"""
import numpy as np, os, sys, json, csv, hashlib, argparse, unicodedata
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench, audit

ROOT = '/tmp/skia-clone'
WIDTH_IN = 4.5
DPI = 600
PANEL_X = (22, 249, 477)
PANEL_W = 204

def cpname(cp):
    try: return unicodedata.name(chr(cp))
    except Exception: return f'U+{cp:04X}'

def panels(path):
    a = np.asarray(Image.open(path).convert('L'))
    out = []
    for x0 in PANEL_X:
        sub = a[:, x0:x0+PANEL_W]
        rows = np.where((sub < 128).sum(1) > 150)[0]
        r0, r1 = rows.min(), rows.max()+1
        sq = sub[r0:r1, :]
        im = Image.fromarray(sq).resize((128, 128), Image.LANCZOS)
        out.append(np.asarray(im) > 127)
    return out

def clean(ax):
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(False)

def outline(ax, m, color='0.15', lw=0.9):
    """Draw a mask as a filled shape with a clean edge, not as upsampled pixels."""
    ax.contourf(np.arange(m.shape[1]), np.arange(m.shape[0]), m.astype(float),
                levels=[0.5, 1.5], colors=[color], antialiased=True)
    ax.set_xlim(-1, m.shape[1]); ax.set_ylim(m.shape[0], -1)
    ax.set_aspect('equal')


def mask_polys(m, k=720):
    """Every closed boundary of a mask as its own smooth print path (x, y), y down.

    plt.contour returns one Path per level that can hold several subpaths joined by a
    MOVETO; resampling across that jump draws a straight chord through the glyph, so the
    subpaths are split first and each is closed on itself.
    """
    import matplotlib.path as mpath
    ft = plt.figure(); at = ft.add_subplot(111)
    cs = at.contour(m.astype(float), [0.5])
    out = []
    for pth in cs.get_paths():
        v, c = pth.vertices, pth.codes
        if c is None:
            chunks = [v]
        else:
            cuts = np.where(c == mpath.Path.MOVETO)[0]
            chunks = [v[a:b] for a, b in zip(cuts, list(cuts[1:]) + [len(v)])]
        for ch in chunks:
            if len(ch) < 8: continue
            r = audit.resample(ch, k)
            if np.allclose(r[0], r[-1]): r = r[:-1]
            out.append((r[:, 1], r[:, 0]))
    plt.close(ft)
    return out

def draw_glyph(ax, m, color='0.10', lw=0.0, z=3):
    for x, y in mask_polys(m):
        ax.fill(x, y, facecolor=color, edgecolor='none', lw=0, zorder=z, antialiased=True)

def draw_shadow(ax, sh, face=None, edge='#1a365d', lw=0.8, alpha=1.0, z=2):
    for x, y in mask_polys(sh):
        if face is not None:
            ax.fill(x, y, facecolor=face, edgecolor='none', lw=0, alpha=alpha, zorder=z, antialiased=True)
        if edge is not None:
            ax.plot(np.r_[x, x[:1]], np.r_[y, y[:1]], color=edge, lw=lw, zorder=z+1,
                    solid_joinstyle='round')

def frame(ax, m, pad=6):
    ax.set_xlim(-pad, m.shape[1]+pad); ax.set_ylim(m.shape[0]+pad, -pad)
    ax.set_aspect('equal')

def plate_basic(m, sh, rank, cp, name, path, n_ori=27):
    fig, ax = plt.subplots(1, 3, figsize=(WIDTH_IN, WIDTH_IN/2.85))
    draw_glyph(ax[0], m)
    ax[0].set_title(f'U+{cp:04X}', fontsize=7.5)
    draw_shadow(ax[1], sh, face='0.72')
    ax[1].set_title(f'shadow {rank} of {n_ori}', fontsize=7.5)
    draw_shadow(ax[2], sh, face='#9db4d0', edge='#2c5282', lw=0.8, alpha=0.75, z=1)
    draw_glyph(ax[2], m, z=3)
    ax[2].set_title('glyph and shadow overlaid', fontsize=7.5)
    for a in ax: clean(a); frame(a, m)
    fig.text(0.5, 0.015, f'{name}  ·  U+{cp:04X}  ·  glyph, assigned shadow, overlay',
             ha='center', fontsize=6.5, color='0.25')
    fig.subplots_adjust(left=0.015, right=0.985, top=0.88, bottom=0.10, wspace=0.05)
    fig.savefig(path, dpi=DPI); plt.close(fig)

def plate_shadow(sh, rank, d, cp, name, path, n_ori=27):
    fig, ax = plt.subplots(figsize=(WIDTH_IN, WIDTH_IN/1.9))
    draw_shadow(ax, sh, face='0.80', edge='#1a365d', lw=0.9)
    frame(ax, sh, pad=8)
    ax.set_title(f'shadow {rank} of {n_ori}   d {d:.3f}', fontsize=7.5)
    clean(ax)
    fig.text(0.5, 0.02, f'{name}  ·  U+{cp:04X}  ·  assigned shadow', ha='center',
             fontsize=6.5, color='0.25')
    fig.subplots_adjust(left=0.03, right=0.97, top=0.86, bottom=0.11)
    fig.savefig(path, dpi=DPI); plt.close(fig)

def _outline(m, k=512):
    """Longest closed boundary of a mask as an (x, y) array. Local, so no contour is ever
    drawn on the plate's own axes (audit.contour_pts uses gca and closes all figures)."""
    polys = mask_polys(m, k=k)
    x, y = max(polys, key=lambda t: len(t[0]))
    return np.stack([x, y], 1)

def _turning(p):
    a = p - np.roll(p, 1, axis=0); b = np.roll(p, -1, axis=0) - p
    na = np.linalg.norm(a, axis=1); nb = np.linalg.norm(b, axis=1)
    ok = (na > 1e-9) & (nb > 1e-9)
    cos = np.clip((a*b).sum(1)/np.where(ok, na*nb, 1), -1, 1)
    return np.degrees(np.arccos(cos)), ok

def plate_advanced(m, sh, cp, name, row, path, n_ori=27):
    """Everything on this plate is recomputed from the two masks, so it cannot disagree
    with the picture. The committed ablation cannot be rebuilt: the theta arrays are gone
    and the per-letter ablation was run on the original masks, not the recovered bank."""
    from matplotlib.collections import LineCollection
    fig, ax = plt.subplots(2, 2, figsize=(WIDTH_IN, WIDTH_IN))
    ax = ax.ravel()
    pg = _outline(m); ps = _outline(sh)
    # 1 point correspondence
    gp = bench.points_of(m, 64); sp = bench.points_of(sh, 64)
    ax[0].set_facecolor('white')
    ax[0].scatter(gp[:, 1], gp[:, 0], s=1.0, c='#2b6cb0', lw=0)
    ax[0].scatter(sp[:, 1], sp[:, 0], s=1.0, c='#c05621', lw=0)
    d2 = ((gp[:, None, :]-sp[None, :, :])**2).sum(-1); j = d2.argmin(1)
    for i in range(0, len(gp), 4):
        ax[0].plot([gp[i, 1], sp[j[i], 1]], [gp[i, 0], sp[j[i], 0]], lw=0.20, c='0.55')
    ax[0].set_title('point correspondence', fontsize=6.5)
    # 2 glyph outline coloured by turning angle
    draw_glyph(ax[1], m, color='0.88')
    ang, ok = _turning(pg)
    segs = np.stack([pg, np.roll(pg, -1, axis=0)], 1)
    cols = np.where(ang < 8, '#2b6cb0', '#c53030')
    ax[1].add_collection(LineCollection(segs, colors=cols, linewidths=1.1))
    ax[1].set_title('outline, straight blue, turning red', fontsize=6.5)
    # 3 turning profiles
    angs, _ = _turning(ps)
    def med(x, k=9):
        return np.array([np.median(x[max(0, i-k//2):i+k//2+1]) for i in range(len(x))])
    ax[2].plot(med(ang), lw=1.0, c='0.15', label='glyph')
    ax[2].plot(med(angs), lw=1.0, c='#2b6cb0', label='shadow')
    ax[2].axhline(8, lw=0.6, c='0.5', ls='--')
    ax[2].set_title('turning angle along the contour, median smoothed', fontsize=6.5)
    ax[2].set_xlabel('contour position', fontsize=6); ax[2].set_ylabel('degrees', fontsize=6)
    ax[2].tick_params(labelsize=5.5); ax[2].legend(fontsize=5.5, frameon=False)
    for sp_ in ('top', 'right'): ax[2].spines[sp_].set_visible(False)
    # 4 overlay
    draw_shadow(ax[3], sh, face='#9db4d0', edge='#2c5282', lw=0.7, alpha=0.75, z=1)
    draw_glyph(ax[3], m, z=3)
    ax[3].set_title('glyph and shadow overlaid', fontsize=6.5)
    for a in (ax[0], ax[1], ax[3]): clean(a); frame(a, m)
    fig.text(0.5, 0.015, f'{name}  ·  U+{cp:04X}  ·  correspondence, turning, overlay',
             ha='center', fontsize=6.5, color='0.25')
    fig.subplots_adjust(left=0.09, right=0.97, top=0.93, bottom=0.13, wspace=0.16, hspace=0.22)
    fig.savefig(path, dpi=DPI); plt.close(fig)

def load_metrics(d):
    with open(os.path.join(d, 'metrics.csv')) as f:
        rows = list(csv.DictReader(f))
    out = {}
    for r in rows:
        cp = int(r['cp'])
        r['distance'] = float(r['distance']); r['rank'] = int(r['rank'])
        r['dist_ablated'] = float(r['dist_ablated']); r['rank_ablated'] = int(r['rank_ablated'])
        r['assigned'] = int(r['assigned'])
        out[cp] = r
    return out

def run(script, letterdir, metricsdir, outdir, limit=None):
    os.makedirs(outdir, exist_ok=True)
    metrics = load_metrics(os.path.join(ROOT, metricsdir))
    d = np.load(f'{ROOT}/data/glyphs/{script}.npz')
    masks = {}
    for i in range(len(d['r'])):
        if str(d['role'][i]) != 'primary': continue
        masks[int(d['cp'][i])] = np.unpackbits(d['r'][i])[:128*128].reshape(128, 128).astype(bool)
    cps = sorted(masks)
    if limit: cps = cps[:limit]
    rows = []
    for cp in cps:
        fn = f'{cp:04X}.png' if os.path.exists(f'{ROOT}/{letterdir}/{cp:04X}.png') else f'{cp:04X}_basic.png'
        p1, sh, p3 = panels(f'{ROOT}/{letterdir}/{fn}')
        m = masks[cp]
        agree = float((p1 == m).mean())
        row = metrics[cp]
        base = f'{outdir}/{cp:04X}'
        plate_basic(m, sh, row['assigned'], cp, script, base+'_basic.png')
        plate_shadow(sh, row['assigned'], row['distance'], cp, script, base+'_shadow.png')
        plate_advanced(m, sh, cp, script, row, base+'_advanced.png')
        meta = dict(cp=cp, char=chr(cp), name=cpname(cp), script=script,
                    assigned_shadow=row['assigned'], distance=row['distance'], rank=row['rank'],
                    dist_ablated=row['dist_ablated'], rank_ablated=row['rank_ablated'],
                    bank_vs_panel1_agreement=agree, plate_width_in=WIDTH_IN, dpi=DPI,
                    source_figure=letterdir+'/'+fn)
        json.dump(meta, open(base+'_meta.json', 'w'), indent=1)
        rows.append(meta)
        print(f'  U+{cp:04X} shadow {row["assigned"]} rank {row["rank"]} agree {agree:.3f}', flush=True)
    with open(f'{outdir}/metrics.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    man = []
    for fn in sorted(os.listdir(outdir)):
        pth = os.path.join(outdir, fn)
        if os.path.isfile(pth):
            man.append(f'{hashlib.sha256(open(pth,"rb").read()).hexdigest()}  {fn}')
    open(f'{outdir}/MANIFEST.sha256', 'w').write('\n'.join(man)+'\n')
    return rows

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('script'); ap.add_argument('letterdir'); ap.add_argument('metricsdir')
    ap.add_argument('outdir'); ap.add_argument('--limit', type=int, default=None)
    a = ap.parse_args()
    run(a.script, a.letterdir, a.metricsdir, a.outdir, limit=a.limit)
