"""Build glyph banks for the very old scripts, same schema as data/build_font_bank.py.

Two selection modes:
  letters  the committed rule: name contains LETTER or SYLLABLE, no ' WITH ', not a mark.
  signs    every assigned codepoint in the script block that renders ink (Mn/Mc/Me excluded).

Names and general categories come from UnicodeData.txt 18.0.0, not from Python's
unicodedata, so codepoints newer than the interpreter are not silently dropped.

One change against the committed builder: the npz `script` field is a sha256-derived id
instead of `abs(hash(script)) % 2**63`, so two runs with different PYTHONHASHSEED produce
byte-identical archives. Masks, codepoints and every other array are unchanged.

    python3 build_ancient.py <Script> <font.ttf> <letters|signs> <outdir>
"""
import os, sys, json, hashlib, collections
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

sys.path.insert(0, str(ROOT / 'data'))
sys.path.insert(0, str(BENCH))
import build_font_bank as B          # render_mask, font_cmap, script_ranges, RES

RES = B.RES

# name and general category per codepoint, from UnicodeData.txt 18.0.0
NAMES = {}
_prev = None
for line in open(UNICODE_DATA, encoding='utf-8'):
    f = line.rstrip('\n').split(';')
    if len(f) < 3:
        continue
    cp = int(f[0], 16)
    nm, cat = f[1], f[2]
    if nm.endswith(', First>'):
        _prev = (cp, cat, nm.split(',')[0])
        continue
    if nm.endswith(', Last>') and _prev:
        for c in range(_prev[0], cp + 1):
            NAMES[c] = (_prev[2], cat)
        _prev = None
        continue
    NAMES[cp] = (nm, cat)

MARKS = {'Mn', 'Mc', 'Me'}


def script_id(script):
    """Deterministic replacement for abs(hash(script)) % 2**63."""
    return int.from_bytes(hashlib.sha256(script.encode()).digest()[:8], 'big') % (2 ** 63)


def repo_path(p):
    """Repo-relative when the file lives in the repo, absolute otherwise."""
    ap = os.path.abspath(p)
    return os.path.relpath(ap, ROOT) if ap.startswith(str(ROOT) + os.sep) else p


def build(script, font_path, mode, outdir, limit=None):
    rngs = B.script_ranges(script)
    if not rngs:
        raise SystemExit(f'{script}: not in Scripts.txt')
    cmap, fam, ver = B.font_cmap(font_path)
    rows, cps, skipped = [], [], []
    for a, b in rngs:
        for cp in range(a, b + 1):
            if cp not in cmap:
                continue
            nm, cat = NAMES.get(cp, ('', 'Cn'))
            if cat in MARKS:
                continue
            if mode == 'letters':
                if not ('LETTER' in nm or 'SYLLABLE' in nm):
                    continue
                if ' WITH ' in nm:
                    continue
            m = B.render_mask(font_path, cp)
            if m is None or m.sum() < 8:
                skipped.append(f'U+{cp:04X}')
                continue
            rows.append(np.packbits(m))
            cps.append(cp)
            if limit and len(rows) >= limit:
                break
        if limit and len(rows) >= limit:
            break
    if not rows:
        raise SystemExit(f'{script}: no glyphs rendered')
    n = len(rows)
    out_path = os.path.join(outdir, script + '.npz')
    np.savez_compressed(
        out_path,
        r=np.array(rows, dtype=np.uint8),
        gid=np.array([int(c) for c in cps], dtype=np.uint64),
        script=np.full(n, script_id(script), dtype=np.uint64),
        cp=np.array(cps, dtype=np.int64),
        role=np.array(['primary'] * n, dtype='<U7'),
        res=np.array(RES, dtype=np.int64),
        schema=np.array(2, dtype=np.int64),
    )
    man = dict(
        script=script, n=n, source='font', selection=mode, font=repo_path(font_path),
        font_family=fam, font_version=ver,
        font_sha256=hashlib.sha256(open(font_path, 'rb').read()).hexdigest(),
        scripts_txt=repo_path(SCRIPTS_TXT),
        scripts_txt_version=open(SCRIPTS_TXT).readline().strip('# \n'),
        scripts_txt_sha256=hashlib.sha256(open(SCRIPTS_TXT, 'rb').read()).hexdigest(),
        unicode_data_sha256=hashlib.sha256(open(UNICODE_DATA, 'rb').read()).hexdigest(),
        normalisation='centred on the mean of boundary points, scaled to unit RMS radius',
        window=B.bench.WINDOW, res=RES, skipped=skipped,
    )
    json.dump(man, open(os.path.join(outdir, script + '.manifest.json'), 'w'), indent=1)
    return man


PLAN = [
    # Egyptian-Meroitic
    ('Egyptian_Hieroglyphs', '/usr/share/fonts/truetype/noto/NotoSansEgyptianHieroglyphs-Regular.ttf', 'signs'),
    ('Meroitic_Cursive', '/usr/share/fonts/truetype/noto/NotoSansMeroitic-Regular.ttf', 'letters'),
    ('Meroitic_Hieroglyphs', '/usr/share/fonts/truetype/noto/NotoSansMeroitic-Regular.ttf', 'signs'),
    # Cuneiform
    ('Cuneiform', '/usr/share/fonts/truetype/noto/NotoSansCuneiform-Regular.ttf', 'signs'),
    ('Old_Persian', '/usr/share/fonts/truetype/noto/NotoSansOldPersian-Regular.ttf', 'signs'),
    # Aegean-Anatolian
    ('Linear_A', '/usr/share/fonts/truetype/noto/NotoSansLinearA-Regular.ttf', 'signs'),
    ('Linear_B', '/usr/share/fonts/truetype/noto/NotoSansLinearB-Regular.ttf', 'signs'),
    ('Anatolian_Hieroglyphs', '/usr/share/fonts/truetype/noto/NotoSansAnatolianHieroglyphs-Regular.ttf', 'signs'),
    ('Cypro_Minoan', str(FONTS / 'NotoSansCyproMinoan-Regular.ttf'), 'signs'),
    # Levantine-Arabian
    ('Old_South_Arabian', '/usr/share/fonts/truetype/noto/NotoSansOldSouthArabian-Regular.ttf', 'letters'),
    ('Old_North_Arabian', '/usr/share/fonts/truetype/noto/NotoSansOldNorthArabian-Regular.ttf', 'letters'),
    # Aramaic-Iranian
    ('Imperial_Aramaic', '/usr/share/fonts/truetype/noto/NotoSansImperialAramaic-Regular.ttf', 'letters'),
    ('Inscriptional_Pahlavi', '/usr/share/fonts/truetype/noto/NotoSansInscriptionalPahlavi-Regular.ttf', 'letters'),
    ('Inscriptional_Parthian', '/usr/share/fonts/truetype/noto/NotoSansInscriptionalParthian-Regular.ttf', 'letters'),
    ('Old_Sogdian', '/usr/share/fonts/truetype/noto/NotoSansOldSogdian-Regular.ttf', 'letters'),
    ('Chorasmian', str(FONTS / 'NotoSansChorasmian-Regular.ttf'), 'letters'),
    # Greek and the West
    ('Greek', '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', 'letters'),
    ('Latin', '/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf', 'letters'),
    ('Old_Italic', '/usr/share/fonts/truetype/noto/NotoSansOldItalic-Regular.ttf', 'letters'),
    ('Caucasian_Albanian', '/usr/share/fonts/truetype/noto/NotoSansCaucasianAlbanian-Regular.ttf', 'letters'),
]

if __name__ == '__main__':
    if len(sys.argv) == 5:
        print(json.dumps(build(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4])['n']))
        raise SystemExit
    import time
    outdir = sys.argv[1] if len(sys.argv) > 1 else str(BANKS)
    budget = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    total = 0
    for script, font, mode in PLAN:
        if os.path.exists(os.path.join(outdir, script + '.npz')):
            continue
        if time.time() - t0 > budget:
            print('BUDGET REACHED', flush=True)
            break
        if not os.path.exists(font):
            print(f'{script}: FONT MISSING {font}', flush=True)
            continue
        t1 = time.time()
        try:
            man = build(script, font, mode, outdir)
        except SystemExit as e:
            print(f'{script}: SKIP {e}', flush=True)
            continue
        total += man['n']
        print(f"{script:24s} {man['n']:5d} {mode:7s} {time.time()-t1:6.1f}s", flush=True)
    print(f'TOTAL {total} glyphs in {time.time()-t0:.1f}s', flush=True)
