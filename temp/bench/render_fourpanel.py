"""Print plate from the PAPER'S four-panel figure, upsampled, one per glyph.

Why this exists: the committed per-letter `<CP>_advanced.png` figure is the paper's four-panel
(point correspondence, before, after, the ablation run summary). Its ablation numbers cannot be
recomputed - the theta arrays were never tracked and a refit on the recovered masks moves the
ranks - so the rebuilt 2x2 plate in temp/print-plates is deliberately NOT that figure. A book
that wants both therefore needs this: the paper's own four-panel at print resolution, and the
rebuilt advanced plate beside it.

This is a resampling, not a redraw. Nothing is recomputed, no number on the plate changes; the
caption says so and gives the upscale factor. Geometry matches the rest of the plate set:
4.5 in wide at 600 ppi.

    python3 temp/bench/render_fourpanel.py runic nabataean palmyrene samaritan
"""
import os, sys, glob, argparse
import numpy as np
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

WIDTH_IN = 4.5
DPI = 600
W = int(WIDTH_IN * DPI)          # 2700
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# where the committed per-letter figures live, and where the plates are written
SRC = {'phoenician': 'working/phoenician/letters'}
OUT = 'temp/print-plates'

def cpname(cp):
    import unicodedata
    try: return unicodedata.name(chr(cp))
    except Exception: return f'U+{cp:04X}'

def one(script, cp, src_path, out_path, name):
    im = Image.open(src_path).convert('RGB')
    w, h = im.size
    scale = W / float(w)
    up = im.resize((W, int(round(h * scale))), Image.LANCZOS)
    fig_h = (up.size[1] + 46) / float(DPI)
    fig = plt.figure(figsize=(WIDTH_IN, fig_h))
    ax = fig.add_axes([0, 46.0 / (up.size[1] + 46), 1, up.size[1] / (up.size[1] + 46.0)])
    ax.imshow(np.asarray(up)); ax.set_axis_off()
    fig.text(0.5, 12.0 / (up.size[1] + 46), 
             f'{name}  ·  U+{cp:04X}  ·  paper four-panel, upsampled {scale:.2f}x, '
             f'numbers as committed', ha='center', fontsize=6.5, color='0.25')
    fig.savefig(out_path, dpi=DPI); plt.close(fig)
    return up.size, scale

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scripts', nargs='*', default=['runic', 'nabataean', 'palmyrene', 'samaritan'])
    a = ap.parse_args()
    total = 0
    for script in a.scripts:
        src = os.path.join(REPO, SRC.get(script, f'temp/{script}/letters'))
        outdir = os.path.join(REPO, OUT, script)
        os.makedirs(outdir, exist_ok=True)
        figs = sorted(glob.glob(os.path.join(src, '*_advanced.png')))
        if not figs:
            print(f'{script}: no committed four-panel in {src} - skipped', flush=True); continue
        for f in figs:
            cp = int(os.path.basename(f).split('_')[0], 16)
            dst = os.path.join(outdir, f'{cp:04X}_fourpanel.png')
            size, scale = one(script, cp, f, dst, script.capitalize())
            total += 1
        print(f'{script}: {len(figs)} four-panel plates from {src} -> {OUT}/{script}/ '
              f'({size[0]}x{size[1]}, {scale:.2f}x)', flush=True)
    print('total', total, flush=True)

if __name__ == '__main__':
    main()
