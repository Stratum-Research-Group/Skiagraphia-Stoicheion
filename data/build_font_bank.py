"""Build a glyph bank for one script from a pinned font, in the same schema as the five
recovered banks.

    python3 data/build_font_bank.py Greek /usr/share/fonts/truetype/noto/NotoSans-Regular.ttf

The five banks already in data/glyphs were recovered from the per-letter figures the pipeline
wrote. A script with no tracked figure has to be drawn, so the font is pinned and recorded:
the manifest carries its name, version and sha256, and the Scripts.txt version and sha256 that
decided which codepoints belong to the script.

Normalisation, as the paper states it for the glyph side: each glyph is centred on the mean of
its boundary points and scaled to unit root-mean-square radius. Rasterising then uses the same
window the bench uses (bench.WINDOW half-width), so the mask means the same thing as the
recovered ones.
"""
import os, sys, json, hashlib, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_erosion, map_coordinates

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'temp', 'bench'))
import bench

SCRIPTS_TXT = '/tmp/Scripts.txt'
RES = bench.RES_SCORE          # 128
RENDER = 1024                  # drawn this big before the normalising resample

def script_ranges(script):
    out = []
    for line in open(SCRIPTS_TXT):
        line = line.split('#')[0].strip()
        if not line or ';' not in line: continue
        r, s = [x.strip() for x in line.split(';')]
        if s != script: continue
        a, _, b = r.partition('..'); a = int(a, 16); b = int(b, 16) if b else a
        out.append((a, b))
    return out

def font_cmap(path):
    from fontTools.ttLib import TTFont
    t = TTFont(path, fontNumber=0, lazy=True)
    cmap = set(t.getBestCmap().keys())
    name = ''
    for rec in t['name'].names:
        if rec.nameID in (4,):
            try: name = rec.toUnicode(); break
            except Exception: pass
    ver = ''
    for rec in t['name'].names:
        if rec.nameID == 5:
            try: ver = rec.toUnicode(); break
            except Exception: pass
    return cmap, name, ver

def render_mask(font_path, cp):
    """Draw one codepoint big, then centre on the boundary mean and scale to unit RMS radius."""
    f = ImageFont.truetype(font_path, RENDER)
    img = Image.new('L', (RENDER*2, RENDER*2), 0)
    d = ImageDraw.Draw(img)
    try:
        d.text((RENDER//2, RENDER//2), chr(cp), fill=255, font=f)
    except Exception:
        return None
    a = np.asarray(img) > 127
    if not a.any(): return None
    ys, xs = np.nonzero(a)
    # boundary: ink that has a non-ink 4-neighbour
    inner = binary_erosion(a, np.ones((3, 3), bool))
    bys, bxs = np.nonzero(a & ~inner)
    if len(bys) < 8: return None
    cy, cx = bys.mean(), bxs.mean()
    r = np.sqrt(((bys-cy)**2 + (bxs-cx)**2).mean())
    if not np.isfinite(r) or r <= 0: return None
    # map normalised coordinates onto the bench's window: x in [-WINDOW, WINDOW] -> [0, RES)
    half = bench.WINDOW
    scale = (RES/2.0)/half
    yy, xx = np.mgrid[0:RES, 0:RES]
    # inverse map: grid pixel -> source pixel
    sy = (yy - RES/2.0)/scale*r + cy
    sx = (xx - RES/2.0)/scale*r + cx
    m = map_coordinates(a.astype(np.float32), [sy, sx], order=1, mode='constant', cval=0.0)
    return (m > 0.5)

def build(script, font_path, out_path, limit=None):
    rngs = script_ranges(script)
    if not rngs:
        raise SystemExit(f'{script}: not in Scripts.txt')
    cmap, fam, ver = font_cmap(font_path)
    rows, cps, skipped = [], [], []
    for a, b in rngs:
        for cp in range(a, b+1):
            if cp not in cmap: continue
            try: nm = __import__('unicodedata').name(chr(cp))
            except ValueError: continue
            if not ('LETTER' in nm or 'SYLLABLE' in nm): continue
            if ' WITH ' in nm: continue   # base letters only: no accent or mark variants
            m = render_mask(font_path, cp)
            if m is None or m.sum() < 8:
                skipped.append(f'U+{cp:04X}'); continue
            rows.append(np.packbits(m)); cps.append(cp)
            if limit and len(rows) >= limit: break
        if limit and len(rows) >= limit: break
    if not rows:
        raise SystemExit(f'{script}: no glyphs rendered')
    n = len(rows)
    np.savez_compressed(
        out_path,
        r=np.array(rows, dtype=np.uint8),
        gid=np.array([int(c) for c in cps], dtype=np.uint64),
        script=np.full(n, abs(hash(script)) % (2**63), dtype=np.uint64),
        cp=np.array(cps, dtype=np.int64),
        role=np.array(['primary']*n, dtype='<U7'),
        res=np.array(RES, dtype=np.int64),
        schema=np.array(2, dtype=np.int64),
    )
    man = dict(
        script=script, n=n, source='font', font=font_path,
        font_family=fam, font_version=ver,
        font_sha256=hashlib.sha256(open(font_path, 'rb').read()).hexdigest(),
        scripts_txt=SCRIPTS_TXT,
        scripts_txt_version=open(SCRIPTS_TXT).readline().strip('# \n'),
        scripts_txt_sha256=hashlib.sha256(open(SCRIPTS_TXT, 'rb').read()).hexdigest(),
        normalisation='centred on the mean of boundary points, scaled to unit RMS radius',
        window=bench.WINDOW, res=RES, skipped=skipped,
    )
    json.dump(man, open(out_path.replace('.npz', '.manifest.json'), 'w'), indent=1)
    print(f'{script}: {n} glyphs from {os.path.basename(font_path)} ({fam} {ver}), skipped {len(skipped)}')
    return man

if __name__ == '__main__':
    if len(sys.argv) < 4:
        raise SystemExit('usage: build_font_bank.py <Script> <font.ttf> <out.npz> [limit]')
    lim = int(sys.argv[4]) if len(sys.argv) > 4 else None
    build(sys.argv[1], sys.argv[2], sys.argv[3], limit=lim)
