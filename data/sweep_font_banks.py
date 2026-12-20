"""Build font banks for every script that has a regular Noto Sans face.

    python3 data/sweep_font_banks.py [--out data/glyphs-font] [--skip-existing] [--budget-seconds N]

Resumes: a script whose .npz and .manifest.json both exist is skipped with --skip-existing.
Prints one line per script and a running total, so a chunked run picks up where the last stopped.
"""
import os, sys, glob, re, time, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_font_bank as B

def fonts():
    out = {}
    for f in sorted(glob.glob('/usr/share/fonts/truetype/noto/NotoSans*.ttf')):
        m = re.match(r'NotoSans([A-Za-z]+?)-Regular\.ttf$', os.path.basename(f))
        if m: out[m.group(1).lower()] = f
    return out

def script_list():
    have = fonts()
    names = set()
    for line in open(B.SCRIPTS_TXT):
        line = line.split('#')[0].strip()
        if not line or ';' not in line: continue
        names.add(line.split(';')[1].strip())
    out = []
    for s in sorted(names):
        key = s.replace(' ', '').replace('-', '').lower()
        if key in have: out.append((s, have[key]))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glyphs-font'))
    ap.add_argument('--skip-existing', action='store_true')
    ap.add_argument('--budget-seconds', type=int, default=100)
    ap.add_argument('--only', default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    total = 0; done = 0; skipped = 0
    todo = script_list()
    if a.only: todo = [t for t in todo if t[0] in a.only.split(',')]
    for script, font in todo:
        if time.time() - t0 > a.budget_seconds:
            print(f'-- budget reached after {done} scripts, {total} glyphs'); break
        slug = script.replace(' ', '')
        npz = os.path.join(a.out, slug + '.npz')
        if a.skip_existing and os.path.exists(npz) and os.path.exists(npz.replace('.npz', '.manifest.json')):
            skipped += 1; continue
        try:
            man = B.build(script, font, npz)
            total += man['n']; done += 1
        except SystemExit as e:
            print(f'{script}: skipped ({e})')
        except Exception as e:
            print(f'{script}: FAILED {type(e).__name__}: {e}')
    print(f'scripts built {done}, glyphs {total}, already present {skipped}, elapsed {time.time()-t0:.0f}s')

if __name__ == '__main__':
    main()
