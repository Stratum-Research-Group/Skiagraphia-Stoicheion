"""36 shape descriptors per glyph, per the spec recorded in temp/STATE-recovered-2026-12-22.md.

  corners      count at 35 deg, count at 50 deg, density                       (3)
  curvature    8-bin turning-angle histogram, mean, std                        (10)
  stroke       6-bin distance-transform histogram, mean, coefficient of var.    (8)
  proportion   log aspect ratio, bbox fill, ink fraction                        (3)
  skeleton     branch count, endpoints, length, branch density, components      (5)
  hu           7 log Hu moments                                                 (7)

The original implementation was lost with the sandbox that built it, so this is a fresh
one written to that spec. Masks are the 128 px banks as stored: each glyph is already
centred on the mean of its boundary points and scaled to unit RMS radius.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, binary_erosion, label


def order_contour(mask):
    """Largest boundary component, walked in nearest-neighbour order."""
    b = mask & ~binary_erosion(mask, np.ones((3, 3), bool))
    lab, n = label(b, np.ones((3, 3), bool))
    if n == 0:
        return None
    sizes = np.bincount(lab.ravel())[1:]
    pts = np.argwhere(lab == (1 + int(np.argmax(sizes))))
    if len(pts) < 8:
        return None
    # greedy nearest-neighbour walk
    remaining = pts.astype(np.float64)
    order = [0]
    used = np.zeros(len(remaining), bool)
    used[0] = True
    cur = remaining[0]
    for _ in range(len(remaining) - 1):
        d = ((remaining - cur) ** 2).sum(1)
        d[used] = np.inf
        j = int(np.argmin(d))
        if not np.isfinite(d[j]):
            break
        used[j] = True
        order.append(j)
        cur = remaining[j]
    return remaining[order]


def resample(c, k=64):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    if d[-1] <= 0:
        return None
    t = np.linspace(0, d[-1], k, endpoint=False)
    return np.stack([np.interp(t, d, c[:, 0]), np.interp(t, d, c[:, 1])], 1)


def zhang_suen(m):
    img = m.astype(np.uint8).copy()
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            P = img
            p2 = np.roll(P, -1, 0); p3 = np.roll(np.roll(P, -1, 0), -1, 1)
            p4 = np.roll(P, -1, 1); p5 = np.roll(np.roll(P, 1, 0), -1, 1)
            p6 = np.roll(P, 1, 0); p7 = np.roll(np.roll(P, 1, 0), 1, 1)
            p8 = np.roll(P, 1, 1); p9 = np.roll(np.roll(P, -1, 0), 1, 1)
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            B = sum(seq[:8])
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.uint8) for i in range(8))
            if step == 0:
                cond = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                cond = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rem = (P == 1) & (B >= 2) & (B <= 6) & (A == 1) & cond
            if rem.any():
                img[rem] = 0
                changed = True
    return img.astype(bool)


def describe(mask):
    m = mask.astype(bool)
    ink = m.sum()
    if ink < 8:
        return None
    ys, xs = np.nonzero(m)
    h = ys.max() - ys.min() + 1
    w = xs.max() - xs.min() + 1
    feats = []

    c = order_contour(m)
    if c is None:
        return None
    c = resample(c, 64)
    if c is None:
        return None
    v = np.diff(np.vstack([c, c[:1]]), axis=0)
    seg = np.linalg.norm(v, axis=1)
    seg[seg == 0] = 1e-9
    ang = np.arctan2(v[:, 1], v[:, 0])
    turn = np.abs((np.diff(np.r_[ang, ang[0]]) + np.pi) % (2 * np.pi) - np.pi)
    perimeter = seg.sum()
    # corners (3)
    feats += [float((turn > np.deg2rad(35)).sum()), float((turn > np.deg2rad(50)).sum()),
              float((turn > np.deg2rad(35)).sum() / perimeter)]
    # curvature (10)
    hist, _ = np.histogram(turn, bins=8, range=(0, np.pi), density=False)
    feats += list(hist / max(hist.sum(), 1)) + [float(turn.mean()), float(turn.std())]
    # stroke (8)
    dt = distance_transform_edt(m)
    wdt = dt[m]
    hist6, _ = np.histogram(wdt, bins=6, range=(0, max(wdt.max(), 1e-6)))
    feats += list(hist6 / max(hist6.sum(), 1)) + [float(wdt.mean()),
                                                  float(wdt.std() / max(wdt.mean(), 1e-9))]
    # proportion (3)
    feats += [float(np.log((h + 1e-9) / (w + 1e-9))), float(ink / (h * w)), float(ink / m.size)]
    # skeleton (5)
    sk = zhang_suen(m)
    nb = np.zeros_like(sk, dtype=np.uint8)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            nb += np.roll(np.roll(sk, dy, 0), dx, 1).astype(np.uint8)
    branch = int((sk & (nb >= 3)).sum())
    ends = int((sk & (nb == 1)).sum())
    length = int(sk.sum())
    _, ncomp = label(sk, np.ones((3, 3), bool))
    feats += [branch, ends, length, float(branch / max(length, 1)), int(ncomp)]
    # hu (7)
    M = m.astype(np.float64)
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]]
    mu = {}
    for p in range(4):
        for q in range(4 - p):
            mu[(p, q)] = ((xx ** p) * (yy ** q) * M).sum()
    xc = mu[(1, 0)] / mu[(0, 0)]
    yc = mu[(0, 1)] / mu[(0, 0)]
    nu = {}
    for (p, q) in list(mu):
        if p + q < 2:
            continue
        c = ((xx - xc) ** p) * ((yy - yc) ** q) * M
        nu[(p, q)] = c.sum() / (mu[(0, 0)] ** (1 + (p + q) / 2.0))
    hu = [
        nu[(2, 0)] + nu[(0, 2)],
        (nu[(2, 0)] - nu[(0, 2)]) ** 2 + 4 * nu[(1, 1)] ** 2,
        (nu[(3, 0)] - 3 * nu[(1, 2)]) ** 2 + (3 * nu[(2, 1)] - nu[(0, 3)]) ** 2,
        (nu[(3, 0)] + nu[(1, 2)]) ** 2 + (nu[(2, 1)] + nu[(0, 3)]) ** 2,
        (nu[(3, 0)] - 3 * nu[(1, 2)]) * (nu[(3, 0)] + nu[(1, 2)]) *
        ((nu[(3, 0)] + nu[(1, 2)]) ** 2 - 3 * (nu[(2, 1)] + nu[(0, 3)]) ** 2) +
        (3 * nu[(2, 1)] - nu[(0, 3)]) * (nu[(2, 1)] + nu[(0, 3)]) *
        (3 * (nu[(3, 0)] + nu[(1, 2)]) ** 2 - (nu[(2, 1)] + nu[(0, 3)]) ** 2),
        (nu[(2, 0)] - nu[(0, 2)]) * ((nu[(3, 0)] + nu[(1, 2)]) ** 2 - (nu[(2, 1)] + nu[(0, 3)]) ** 2) +
        4 * nu[(1, 1)] * (nu[(3, 0)] + nu[(1, 2)]) * (nu[(2, 1)] + nu[(0, 3)]),
        (3 * nu[(2, 1)] - nu[(0, 3)]) * (nu[(3, 0)] + nu[(1, 2)]) *
        ((nu[(3, 0)] + nu[(1, 2)]) ** 2 - 3 * (nu[(2, 1)] + nu[(0, 3)]) ** 2) -
        (nu[(3, 0)] - 3 * nu[(1, 2)]) * (nu[(2, 1)] + nu[(0, 3)]) *
        (3 * (nu[(3, 0)] + nu[(1, 2)]) ** 2 - (nu[(2, 1)] + nu[(0, 3)]) ** 2),
    ]
    feats += [float(np.sign(x) * np.log10(1 + abs(x))) for x in hu]
    return np.array(feats, dtype=np.float64)
