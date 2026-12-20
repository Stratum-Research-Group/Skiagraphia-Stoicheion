"""Build data/glyphs/<Script>.npz, one glyph bank per script, from the letter images in the tree.

Schema (inferred from the four consumers, then keyed so it is not indexed on Unicode):

    r       uint8   (n, res*res/8)  packed bits, bitorder big, row-major
    gid     unicode (n,)            stable glyph id, unique inside the script, never derived
                                    from an ordering: it is the source image's own stem
    script  unicode (n,)            script key, repeated per row so banks concatenate
    cp      int64   (n,)            Unicode codepoint where the script has one, else -1
    role    unicode (n,)            'primary'; the field fit.py and fit_object.py filter on
    res     int64   scalar          storage resolution, 128
    schema  int64   scalar          2

Only r, cp and role are read by temp/bench/fit.py, fit_object.py, audit.py and
diagnose.py, so this bank still loads in all four unchanged.  gid and script are the keys;
cp is an optional attribute.  The derivation of every field, the ambiguities and the option
taken at each are in data/glyphs/SCHEMA.md; every pinned constant is in the block below.

Two kinds of input image are accepted, chosen per script in data/glyphs/inputs.json:

  panel   (every set tracked today) the per-letter diagnostic figure.  Panel 1 of a
          three-panel figure, panel 2 of the four-panel "advanced" figure, is imshow() of
          the 128x128 bank mask itself, so the mask is read back out of the panel.  No
          glyph raster is tracked in this repository, and re-rendering from a font would
          put a font stack between two machines that must agree.  See SCHEMA.md,
          ambiguity 1.
  raster  a plain glyph image, one per file.  Binarised, centred on the mean of its
          boundary points, scaled to unit RMS boundary radius and rasterised at 128 on a
          normalised half-width of 2.2, which is the normalisation the paper states and
          the one bench.raster and diagnose.renorm implement.  Not used by any set tracked
          today; it is the path a new inventory arrives on.

Run from the repository root:

    python3 data/build_glyphs.py

Deterministic by construction: inputs are sorted, luma is integer, every threshold is an
integer comparison, the panel box is found by an exhaustive search whose ties break on a
summed residual, and the npz is written with a hand-built .npy header inside a zip with
fixed timestamps.  Two machines produce byte-identical files.  The numpy and Pillow
versions used are recorded in the manifest; they cannot change the bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import zipfile

import numpy as np
from PIL import Image

# ---------------------------------------------------------------------------
# Pinned choices.  This is the one place to change the schema or the decode.
# ---------------------------------------------------------------------------

SCHEMA = 2
RES = 128                  # storage resolution: fit.RES_SCORE, and the [:res*res] slice in
                           # fit.glyph_set / fit_object.masks_from_npz
BITORDER = "big"           # np.packbits default, the default np.unpackbits both loaders use,
                           # and the convention of temp/pool_fixed.npz
MASK_PANEL = {3: 0, 4: 1}  # mask panel by panel count: basic figure panel 1, advanced panel 2
PANEL_WHITE = 250          # a pixel this bright is figure background, not panel
LUMA_NUM = (299, 587, 114)  # integer luma, so PIL convert("L") cannot drift between versions
MASK_SPLIT = 127           # panel pixel above this is ink (8-bit: black 0, white 255)
BOX_SEARCH_PX = 2          # +- search around the detected panel box, panel pixels
BOX_SEARCH_PX_WIDE = 4     # +- fallback when the cached box does not explain a panel
EDGE_MARGIN = 1            # panel pixels excluded from the fit check (antialiased spines)
BAD_PIXEL = 40             # model/panel difference above this is a mismatch, 0-255
MODEL_WARN = 0.02          # share of panel pixels that may disagree before a warning
WINDOW = 2.2               # raster mode: normalised half-width, same as bench.WINDOW
NO_CODEPOINT = -1          # cp value for a script with no Unicode codepoints
GID_DTYPE = "<U64"
SCRIPT_DTYPE = "<U64"
CP_DTYPE = "<i8"
ROLE_DTYPE = "<U7"
ROLE_PRIMARY = "primary"

DEFAULTS = {"mode": "auto", "codepoint": "hex", "script": None}

# One panel box per figure class, calibrated on the first file of that class.  Keyed on the
# image shape, panel count, mask panel and the detected panel box, all of which are fixed
# for a figure produced by one function at one size.
_BOX_CACHE = {}

# ---------------------------------------------------------------------------
# image decode
# ---------------------------------------------------------------------------


def luma(path):
    """8-bit luma of a tracked image, computed with integer weights."""
    with Image.open(path) as im:
        im.load()
        if im.mode == "L":
            a = np.asarray(im, dtype=np.uint8)
        elif im.mode in ("RGBA", "RGB"):
            a = np.asarray(im.convert("RGBA"), dtype=np.uint8)
            if (a[..., 3] != 255).any():
                raise SystemExit(f"{path}: alpha channel is not opaque")
            r, g, b = (a[..., i].astype(np.uint32) for i in range(3))
            a = ((LUMA_NUM[0] * r + LUMA_NUM[1] * g + LUMA_NUM[2] * b) // 1000).astype(np.uint8)
        else:
            raise SystemExit(f"{path}: unsupported image mode {im.mode}")
    return a


def panel_groups(a):
    """Bounding boxes (y0, y1, x0, x1) of the image panels, left to right.

    The figure background is white; every panel is a filled axes box, black or grey, so a
    column is inside a panel when any pixel in the panel band is below white.  The band is
    the rows whose non-white count is over half the widest row, which excludes the titles.
    """
    nb = a < PANEL_WHITE
    rc = nb.sum(1)
    if rc.max() == 0:
        return []
    rows = np.flatnonzero(rc > 0.5 * rc.max())
    y0, y1 = int(rows.min()), int(rows.max())
    idx = np.flatnonzero(nb[y0 : y1 + 1].any(0))
    if idx.size == 0:
        return []
    groups, start, prev = [], int(idx[0]), int(idx[0])
    for c in idx[1:]:
        c = int(c)
        if c != prev + 1:
            groups.append((y0, y1, start, prev))
            start = c
        prev = c
    groups.append((y0, y1, start, prev))
    return groups


def _cell_map(h, w, n=RES):
    """(n, h) and (n, w) 0/1 maps: which panel pixels belong to which source cell.

    A panel pixel belongs to the cell its centre falls in.  Built as matrices so the
    accumulation is two matrix products rather than a scatter.
    """
    sy = np.clip(np.floor((np.arange(h) + 0.5) * n / h).astype(int), 0, n - 1)
    sx = np.clip(np.floor((np.arange(w) + 0.5) * n / w).astype(int), 0, n - 1)
    ry = np.zeros((n, h), np.int64)
    ry[sy, np.arange(h)] = 1
    rx = np.zeros((n, w), np.int64)
    rx[sx, np.arange(w)] = 1
    return ry, rx


def recover_mask(a, box):
    """Read the 128x128 mask out of a panel box.

    Each source cell takes the mean of the panel pixels whose centres fall inside it and is
    ink when that mean is above MASK_SPLIT, compared in integer arithmetic.  Averaging
    cancels the render's edge blend symmetrically; sampling a single pixel does not, which
    costs several pixels per glyph on the denser panels.
    """
    y0, y1, x0, x1 = box
    sub = a[y0 : y1 + 1, x0 : x1 + 1].astype(np.int64)
    ry, rx = _cell_map(*sub.shape)
    acc = ry @ sub @ rx.T
    cnt = np.outer(ry.sum(1), rx.sum(1))
    return 2 * acc > 255 * cnt


def _coverage(edges, n):
    """(len(edges)-1, n): share of each source cell inside each destination pixel."""
    lo = edges[:-1][:, None]
    hi = edges[1:][:, None]
    i = np.arange(n)[None, :]
    cov = np.clip(np.minimum(hi, i + 1) - np.maximum(lo, i), 0.0, None)
    s = cov.sum(1, keepdims=True)
    return cov / np.where(s == 0, 1, s)


def box_model(mask, box):
    """What the panel would look like as a box-filtered render of `mask`."""
    y0, y1, x0, x1 = box
    n = mask.shape[0]
    cy = _coverage(np.linspace(0, n, (y1 - y0 + 1) + 1), n)
    cx = _coverage(np.linspace(0, n, (x1 - x0 + 1) + 1), n)
    return 255.0 * (cy @ mask.astype(np.float64) @ cx.T)


def panel_fit(a, box):
    """(mismatched pixels, mask, worst residual, compared pixels) for one candidate box."""
    m = recover_mask(a, box)
    res = np.abs(box_model(m, box) - a[box[0] : box[1] + 1, box[2] : box[3] + 1])
    e = EDGE_MARGIN
    inner = res[e:-e, e:-e]
    return int((inner > BAD_PIXEL).sum()), m, float(inner.max()), int(inner.size)


def search_box(a, box, span=BOX_SEARCH_PX):
    """Exhaustive search of the panel box by +-span pixels; the box that explains the panel wins.

    Candidates are enumerated in a fixed order and ties break on the summed residual, so the
    answer never depends on iteration order.
    """
    y0, y1, x0, x1 = box
    h, w = a.shape
    e = EDGE_MARGIN
    best = None
    for dy0 in range(-span, span + 1):
        for dy1 in range(-span, span + 1):
            for dx0 in range(-span, span + 1):
                for dx1 in range(-span, span + 1):
                    b = (y0 + dy0, y1 + dy1, x0 + dx0, x1 + dx1)
                    if b[0] < 0 or b[2] < 0 or b[1] >= h or b[3] >= w or b[1] <= b[0] or b[3] <= b[2]:
                        continue
                    m = recover_mask(a, b)
                    res = np.abs(box_model(m, b) - a[b[0] : b[1] + 1, b[2] : b[3] + 1])
                    inner = res[e:-e, e:-e]
                    key = (int((inner > BAD_PIXEL).sum()), float(inner.mean()))
                    if best is None or key < best[0]:
                        best = (key, b)
    if best is None:
        raise SystemExit("no candidate panel box")
    return best[1]


def mask_from_panel(path, panel=None):
    a = luma(path)
    groups = panel_groups(a)
    idx = MASK_PANEL.get(len(groups)) if panel is None else panel
    if idx is None or idx >= len(groups):
        raise SystemExit(f"{path}: {len(groups)} panels, no mask panel defined "
                         f"(set \"panel\" for this script in data/glyphs/inputs.json)")
    detected = groups[idx]
    key = (a.shape, len(groups), idx, detected)
    box = _BOX_CACHE.get(key)
    if box is None:
        box = search_box(a, detected)
        _BOX_CACHE[key] = box
    score, mask, worst, area = panel_fit(a, box)
    if score > MODEL_WARN * area:                       # layout moved: search again
        box = search_box(a, detected, span=BOX_SEARCH_PX_WIDE)
        score, mask, worst, area = panel_fit(a, box)
    return mask, box, score, worst, area


def mask_from_raster(path):
    """Binarise, centre on the boundary mean, scale to unit RMS, rasterise at RES.

    This is the normalisation the paper states for both sides of the comparison and the one
    bench.raster and diagnose.renorm implement, restated here so the builder does not import
    the bench.  Not used by any set tracked today.
    """
    from scipy.ndimage import binary_closing, binary_erosion, binary_fill_holes

    a = luma(path)
    mask = a > MASK_SPLIT
    if not mask.any():
        raise SystemExit(f"{path}: no ink found")
    boundary = mask & ~binary_erosion(mask, np.ones((3, 3)))
    ys, xs = np.nonzero(boundary)
    if len(ys) < 8:
        ys, xs = np.nonzero(mask)
    pts = np.stack([ys, xs], 1).astype(np.float64)
    c = pts.mean(0)
    rms = float(np.sqrt(((pts - c) ** 2).sum(1).mean())) or 1.0
    q = (pts - c) / rms
    out = np.zeros((RES, RES), bool)
    gi = ((q[:, 0] / WINDOW + 1) * 0.5 * (RES - 1)).round().astype(int)
    hi = ((q[:, 1] / WINDOW + 1) * 0.5 * (RES - 1)).round().astype(int)
    ok = (gi >= 0) & (gi < RES) & (hi >= 0) & (hi < RES)
    out[gi[ok], hi[ok]] = True
    out = binary_closing(out, np.ones((3, 3)), iterations=2)
    return binary_fill_holes(out), None, None, None, None


# ---------------------------------------------------------------------------
# inventory
# ---------------------------------------------------------------------------


def load_inputs(root):
    path = os.path.join(root, "data", "glyphs", "inputs.json")
    if not os.path.exists(path):
        return {}, path
    with open(path) as f:
        return json.load(f), path


def discover(root):
    """[(script dir name, letters dir)] sorted by name.  Any directory of letter images is a script.

    The set is open on purpose: a new script is a new directory of images, not an entry in a
    list inside this file.
    """
    found = []
    for parent in ("temp", "working"):
        base = os.path.join(root, parent)
        if not os.path.isdir(base):
            continue
        for d in sorted(os.listdir(base)):
            letters = os.path.join(base, d, "letters")
            if os.path.isdir(letters):
                found.append((d, letters))
    return sorted(found, key=lambda t: t[0])


def letter_files(letters_dir):
    """{gid: (primary path, crosscheck path or None)}, sorted by gid.

    A file is <gid>.png, or <gid>_basic.png / <gid>_advanced.png.  The gid is the stem the
    inventory gave the image; nothing here renumbers or reorders it.
    """
    by_gid = {}
    for name in sorted(os.listdir(letters_dir)):
        if not name.lower().endswith(".png"):
            continue
        stem = name[:-4]
        by_gid.setdefault(stem.split("_")[0], {})[stem] = os.path.join(letters_dir, name)
    out = {}
    for gid, stems in by_gid.items():
        basic = stems.get(f"{gid}_basic")
        advanced = stems.get(f"{gid}_advanced")
        plain = stems.get(gid)
        primary = basic or plain
        cross = advanced if (advanced and advanced != primary) else (
            plain if (plain and plain != primary) else None)
        if primary is None:
            raise SystemExit(f"{gid}: no image to read the mask from")
        out[gid] = (primary, cross)
    return dict(sorted(out.items()))


def codepoint(gid, rule):
    if rule == "none":
        return NO_CODEPOINT
    if rule != "hex":
        raise SystemExit(f"unknown codepoint rule {rule!r} for gid {gid!r}")
    try:
        return int(gid, 16)
    except ValueError:
        raise SystemExit(f"gid {gid!r} is not hex; set \"codepoint\": \"none\" for this "
                         f"script in data/glyphs/inputs.json")


# ---------------------------------------------------------------------------
# deterministic npz
# ---------------------------------------------------------------------------


def npy_bytes(arr, descr):
    """A .npy v1.0 member whose header this script writes, so the bytes are fixed."""
    header = "{'descr': '%s', 'fortran_order': False, 'shape': %s, }" % (
        descr, tuple(int(s) for s in arr.shape))
    pad = 64 - (10 + len(header) + 1) % 64
    header = header + " " * pad + "\n"
    return (b"\x93NUMPY\x01\x00" + len(header).to_bytes(2, "little")
            + header.encode("latin1") + arr.tobytes())


def write_npz(path, members):
    """members: [(name, array, descr)] -> byte-identical zip on any machine."""
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        for name, arr, descr in members:
            if arr.dtype != np.dtype(descr):
                raise SystemExit(f"{path}: {name} has dtype {arr.dtype}, header would say {descr}")
            info = zipfile.ZipInfo(name + ".npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            z.writestr(info, npy_bytes(arr, descr))
    os.replace(tmp, path)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_array(arr):
    h = hashlib.sha256()
    h.update(str(arr.dtype).encode())
    h.update(str(arr.shape).encode())
    h.update(np.ascontiguousarray(arr).tobytes())
    return h.hexdigest()


# ---------------------------------------------------------------------------
# build
# ---------------------------------------------------------------------------


def build_set(script, letters_dir, outdir, root, cfg):
    files = letter_files(letters_dir)
    mode = cfg["mode"]
    gids, rows, prov = [], [], []
    for gid, (primary, cross) in files.items():
        if mode == "auto":
            use = "panel" if len(panel_groups(luma(primary))) in MASK_PANEL else "raster"
        else:
            use = mode
        reader = mask_from_panel if use == "panel" else mask_from_raster
        mask, box, score, worst, area = reader(primary)
        entry = {
            "gid": gid,
            "cp": codepoint(gid, cfg["codepoint"]),
            "source": os.path.relpath(primary, root),
            "mode": use,
            "ink_pixels": int(mask.sum()),
        }
        if use == "panel":
            entry["box"] = [int(v) for v in box]
            entry["model_mismatch"] = score
            entry["model_mismatch_fraction"] = round(score / area, 5)
            entry["model_worst"] = round(worst, 3)
            if score > MODEL_WARN * area:
                entry["warning"] = (f"{score} of {area} panel pixels are not explained by "
                                    f"the recovered mask")
            if cross is not None:
                m2, box2, score2, _, _ = mask_from_panel(cross)
                entry["crosscheck"] = {
                    "source": os.path.relpath(cross, root),
                    "box": [int(v) for v in box2],
                    "model_mismatch": score2,
                    "agrees": bool(np.array_equal(mask, m2)),
                    "differing_pixels": int((mask != m2).sum()),
                }
        gids.append(gid)
        rows.append(np.packbits(mask, bitorder=BITORDER))
        prov.append(entry)

    r = np.stack(rows).astype(np.uint8)
    gid = np.array(gids, dtype=GID_DTYPE)
    script_col = np.array([script] * len(gids), dtype=SCRIPT_DTYPE)
    cp = np.array([e["cp"] for e in prov], dtype=np.dtype(CP_DTYPE))
    role = np.array([ROLE_PRIMARY] * len(gids), dtype=ROLE_DTYPE)

    path = os.path.join(outdir, f"{script}.npz")
    write_npz(path, [("r", r, "|u1"), ("gid", gid, GID_DTYPE), ("script", script_col, SCRIPT_DTYPE),
                     ("cp", cp, CP_DTYPE), ("role", role, ROLE_DTYPE),
                     ("res", np.array(RES, np.int64), CP_DTYPE),
                     ("schema", np.array(SCHEMA, np.int64), CP_DTYPE)])
    arrays = {"r": r, "gid": gid, "script": script_col, "cp": cp, "role": role}
    return path, arrays, prov


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=None, help="repository root (default: parent of data/)")
    ap.add_argument("--out", default=None, help="output directory (default: <root>/data/glyphs)")
    ap.add_argument("--manifest", default=None, help="manifest path (default: <out>/manifest.json)")
    ap.add_argument("--only", default=None, help="build one script, by directory name")
    args = ap.parse_args()

    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outdir = args.out or os.path.join(root, "data", "glyphs")
    manifest_path = args.manifest or os.path.join(outdir, "manifest.json")
    os.makedirs(outdir, exist_ok=True)

    inputs, inputs_path = load_inputs(root)
    sets = discover(root)
    if not sets:
        raise SystemExit(f"no <set>/letters directories under {root}/temp or {root}/working")
    if args.only:
        sets = [s for s in sets if s[0] == args.only]
        if not sets:
            raise SystemExit(f"no script directory named {args.only!r}")

    manifest = {
        "schema": SCHEMA,
        "fields": {
            "r": f"uint8 packed bits, shape (n, {RES * RES // 8}), bitorder {BITORDER}",
            "gid": "stable glyph id, unique within the script, from the source image stem",
            "script": "script key, repeated per row",
            "cp": f"Unicode codepoint, {NO_CODEPOINT} where the script has none",
            "role": f"'{ROLE_PRIMARY}' (the field fit.py and fit_object.py filter on)",
            "res": f"storage resolution, {RES}",
            "schema": SCHEMA,
        },
        "keys": ["script", "gid"],
        "attributes": ["cp"],
        "order": "rows sorted by gid, ascending; ids never renumbered",
        "environment": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "pillow": getattr(Image, "__version__", "unknown"),
        },
        "builder": {
            "path": os.path.relpath(os.path.abspath(__file__), root),
            "sha256": sha256_file(os.path.abspath(__file__)),
            "inputs": os.path.relpath(inputs_path, root),
        },
        "scripts": {},
    }

    for name, letters_dir in sets:
        cfg = dict(DEFAULTS)
        cfg.update(inputs.get(name, {}))
        script = cfg["script"] or (name[:1].upper() + name[1:])
        path, arrays, prov = build_set(script, letters_dir, outdir, root, cfg)
        xc = [e["crosscheck"] for e in prov if "crosscheck" in e]
        manifest["scripts"][script] = {
            "npz": os.path.relpath(path, root),
            "sha256": sha256_file(path),
            "arrays_sha256": {k: sha256_array(v) for k, v in arrays.items()},
            "n_glyphs": int(arrays["r"].shape[0]),
            "shapes": {k: list(v.shape) for k, v in arrays.items()},
            "dtypes": {k: str(v.dtype) for k, v in arrays.items()},
            "letters_dir": os.path.relpath(letters_dir, root),
            "settings": cfg,
            "gids": prov,
            "crosschecked": len(xc),
            "crosscheck_agrees": sum(1 for e in xc if e["agrees"]),
            "panel_warnings": sum(1 for e in prov if "warning" in e),
        }
        print(f"{script:14s} {arrays['r'].shape[0]:3d} glyphs  {sha256_file(path)[:16]}  "
              f"panel warnings {manifest['scripts'][script]['panel_warnings']}  "
              f"crosschecked {len(xc)} ({manifest['scripts'][script]['crosscheck_agrees']} agree)",
              flush=True)

    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"wrote {os.path.relpath(manifest_path, root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
