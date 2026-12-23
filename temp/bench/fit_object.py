"""Fit the two pieces the paper says are missing, each with the control that decides
whether the fit means anything.

Arm 1, the object: fit theta, the 4M+7 parameters of the tube, harmonics included, to
a letter bank by minimising the mean matched Chamfer over a one-to-one assignment.

Arm 2, the null: fit the same parameters, same optimiser, same budget, to a bank drawn
from a matched random family. A 19-parameter fit always beats random objects, so the
random-object comparison cannot carry the claim. The fitted null can: if fitting to
squiggles reaches the same objective as fitting to letters, the fit has no
discriminative power and the table it produces is noise.

The letter-to-orientation table is the assignment the fit returns. Its gate is
stability across seeds and budgets, not its existence.

Usage
  python3 fit_object.py --mode synthetic --budget 120 --nulls 2 --seed 0
  python3 fit_object.py --mode real --glyphs ../data/glyphs/Phoenician.npz --budget 3000 --nulls 5 --seed 0

Modes
  synthetic   letters are the shadows of a known theta*, so recovery has a right answer.
              This is the fitter's positive control and needs no external data.
  real        letters come from a glyph bank npz with fields r (packed bits), cp, role.

Writes <out>/fit_object-<mode>-b<budget>-s<seed>.json and prints the gates.
"""
import argparse, json, os, re, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench, fit
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment, differential_evolution

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_PROTOCOL = os.path.join(ROOT, 'working', 'object-fit', 'PROTOCOL.md')


def load_protocol_thresholds(path=DEFAULT_PROTOCOL):
    """Read G3 and G4 thresholds from PROTOCOL.md so gates cannot drift from the spec."""
    text = open(path, encoding='utf-8').read()
    m_g3_floor = re.search(r'\*\*G3 global recovery\*\*.*?(?:at or below|<=)\s*([0-9.]+)\s*x\s*the shadow floor', text)
    m_g3_top1 = re.search(r'\*\*G3 global recovery\*\*.*?top-1\s*=\s*(\d+)/(\d+)', text)
    m_g4_z = re.search(r'\*\*G4 fitted-null separation\*\*.*?z\s*<=\s*(-?[0-9.]+)', text)
    m_g4_k = re.search(r'\*\*G4 fitted-null separation\*\*.*?K\s*>=\s*(\d+)', text)
    if not (m_g3_floor and m_g3_top1 and m_g4_z and m_g4_k):
        raise RuntimeError(f'Could not parse G3/G4 thresholds from {path}')
    return dict(
        g3_floor_frac=float(m_g3_floor.group(1)),
        g3_top1_frac=float(m_g3_top1.group(1)) / float(m_g3_top1.group(2)),
        g4_z_max=float(m_g4_z.group(1)),
        g4_min_nulls=int(m_g4_k.group(1)),
    )

RES = bench.RES_SCORE
M = bench.M
BOUNDS = ([(-1.5, 1.5)] * (4 * M)
          + [(0.05, 0.7), (-0.8, 0.8), (-3.0, 3.0), (0.5, 2.0)]
          + [(-0.5, 0.5)] * 3)


def shadow_masks(theta, res=RES):
    S = bench.surface(theta)
    frames = bench.orientations()
    return [bench.raster(*bench.project(S, frames[k]), res) for k in range(bench.N_ORI)]


def masks_from_npz(path):
    d = np.load(path)
    out = []
    for i in range(len(d['r'])):
        if str(d['role'][i]) != 'primary':
            continue
        m = np.unpackbits(d['r'][i])[:RES * RES].reshape(RES, RES).astype(bool)
        out.append((int(d['cp'][i]), m))
    return out


def bank_from_theta(theta):
    """Letters are the shadows themselves: the fit's answer is known in advance."""
    return [(i, m) for i, m in enumerate(shadow_masks(theta))]


def random_bank(n, rng):
    """The repo's matched random family: closed radial Fourier curves, |r| normalised."""
    out = []
    for i in range(n):
        t = np.linspace(0, 2 * np.pi, 500, endpoint=False)
        r = np.ones_like(t)
        for k in (2, 3, 4, 5):
            r += rng.normal(0, 0.22) * np.cos(k * t + rng.uniform(0, 2 * np.pi))
        r = np.abs(r)
        r /= r.max()
        out.append((i, bench.raster(r * np.cos(t), r * np.sin(t), RES)))
    return out


def prep(glyphs):
    gp = np.array([bench.points_of(m) for _, m in glyphs])
    ge = [distance_transform_edt(~m).astype(np.float32) for _, m in glyphs]
    return gp, ge


def evaluate(theta, gp, ge, frames):
    sm = shadow_masks(theta)
    sp = np.array([bench.points_of(m) for m in sm])
    se = [distance_transform_edt(~m).astype(np.float32) for m in sm]
    D = bench.chamfer_matrix(gp, ge, sp, se)          # (orientations, letters)
    r, c = linear_sum_assignment(D)
    table = {int(letter): int(ori) for ori, letter in zip(r, c)}
    return float(D[r, c].mean()), table, [float(D[table[i], i]) for i in range(len(gp))]


def fit_to(glyphs, budget, seed, frames):
    gp, ge = prep(glyphs)
    popsize = 4
    maxiter = max(1, int(budget / (popsize * len(BOUNDS))))
    nfev = [0]

    def f(x):
        nfev[0] += 1
        return evaluate(x, gp, ge, frames)[0]

    t0 = time.time()
    res = differential_evolution(f, BOUNDS, popsize=popsize, maxiter=maxiter, seed=seed,
                                 polish=False, init='latinhypercube', tol=0,
                                 updating='immediate')
    obj, table, dists = evaluate(res.x, gp, ge, frames)
    return dict(theta=[float(x) for x in res.x], objective=obj, table=table,
                dists=dists, nfev=nfev[0], seconds=round(time.time() - t0, 1))


Z_CONVENTION = '(object - null_mean) / null_sd (negative is better; matches PROTOCOL.md G4)'


def z_and_p(obj, nulls):
    nulls = np.asarray(nulls, float)
    sd = nulls.std(ddof=1) if len(nulls) > 1 else float('nan')
    z = float((obj - nulls.mean()) / sd) if sd and sd > 0 else float('nan')
    p = float((1 + int((nulls <= obj).sum())) / (1 + len(nulls)))
    return z, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['synthetic', 'real'], required=True)
    ap.add_argument('--glyphs', default=None)
    ap.add_argument('--budget', type=int, default=120)
    ap.add_argument('--nulls', type=int, default=2)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--out', default='../../working/object-fit')
    ap.add_argument('--theta-star', default=None,
                    help='synthetic mode: .npy of the true theta, else one is drawn')
    ap.add_argument('--protocol', default=DEFAULT_PROTOCOL,
                    help='PROTOCOL.md path from which G3/G4 thresholds are read')
    a = ap.parse_args()
    thr = load_protocol_thresholds(a.protocol)
    os.makedirs(a.out, exist_ok=True)
    frames = bench.orientations()

    if a.mode == 'synthetic':
        if a.theta_star and os.path.exists(a.theta_star):
            theta_star = np.load(a.theta_star)
            star_src = a.theta_star
        else:
            rng = np.random.default_rng(a.seed + 1000)
            theta_star = np.zeros(bench.K)
            theta_star[0:2] = rng.normal(0, 0.6, 2)
            theta_star[2:4] = rng.normal(0, 0.6, 2)
            theta_star[4:8] = rng.normal(0, 0.35, 4)
            theta_star[8:12] = rng.normal(0, 0.2, 4)
            theta_star[12] = rng.uniform(0.4, 0.8)
            theta_star[13] = rng.uniform(-0.4, 0.6)
            theta_star[14] = rng.uniform(-1.5, 1.5)
            theta_star[15] = 1.0
            star_src = f'drawn, seed {a.seed + 1000}'
        letters = bank_from_theta(theta_star)
        truth = {i: i for i in range(len(letters))}
    else:
        if not a.glyphs or not os.path.exists(a.glyphs):
            raise SystemExit('real mode needs --glyphs pointing at a bank npz')
        letters = masks_from_npz(a.glyphs)
        theta_star = None
        truth = None

    # floor: how close two distinct shadows of the true object sit to each other
    if theta_star is not None:
        sm = shadow_masks(theta_star)
        sp = np.array([bench.points_of(m) for m in sm])
        se = [distance_transform_edt(~m).astype(np.float32) for m in sm]
        Dss = bench.chamfer_matrix(sp, se, sp, se)
        iu = np.triu_indices(bench.N_ORI, 1)
        floor = float(np.median(Dss[iu]))
    else:
        floor = float('nan')

    t0 = time.time()
    obj_arm = fit_to(letters, a.budget, a.seed, frames)
    print(f'object fit: objective {obj_arm["objective"]:.4f} nfev {obj_arm["nfev"]} '
          f'{obj_arm["seconds"]}s', flush=True)

    null_objs, null_tables = [], []
    for i in range(a.nulls):
        rng = np.random.default_rng(a.seed + 101 + i)
        bank = random_bank(len(letters), rng)
        arm = fit_to(bank, a.budget, a.seed + 101 + i, frames)
        null_objs.append(arm['objective'])
        null_tables.append(arm['table'])
        print(f'null {i + 1}/{a.nulls}: objective {arm["objective"]:.4f} '
              f'nfev {arm["nfev"]} {arm["seconds"]}s', flush=True)

    if a.nulls > 0:
        z, p = z_and_p(obj_arm['objective'], null_objs)
    else:
        z, p = None, None

    gates = {'protocol_thresholds': thr, 'budget': a.budget, 'nulls': a.nulls}
    if truth is not None:
        agree = float(np.mean([obj_arm['table'].get(i, -1) == truth[i] for i in truth]))
        ratio = float(obj_arm['objective'] / floor) if floor else None
        gates['G3_top1'] = agree
        gates['G3_top1_pass'] = bool(agree >= thr['g3_top1_frac'])
        gates['G3_objective_vs_floor'] = ratio
        gates['G3_floor_pass'] = bool(floor and obj_arm['objective'] <= thr['g3_floor_frac'] * floor)
        gates['G3_global_recovery_pass'] = bool(gates['G3_top1_pass'] and gates['G3_floor_pass'])
    if z is not None:
        gates['G4_z'] = z
        gates['G4_z_convention'] = Z_CONVENTION
        gates['G4_p'] = p
        gates['G4_p_floor'] = round(1.0 / (1.0 + a.nulls), 3)
        k_ok = bool(a.nulls >= thr['g4_min_nulls'])
        gates['G4_k_sufficient'] = k_ok
        gates['G4_state'] = 'evaluated' if k_ok else 'unevaluable'
        gates['G4_separation_pass'] = (
            bool(z <= thr['g4_z_max'] and obj_arm['objective'] < min(null_objs))
            if k_ok else None
        )

    out = dict(mode=a.mode, budget=a.budget, nulls=a.nulls, seed=a.seed,
               n_letters=len(letters), theta_star_source=star_src if a.mode == 'synthetic' else None,
               theta_star=None if theta_star is None else [float(x) for x in theta_star],
               shadow_floor=floor, object=obj_arm, null_objectives=null_objs,
               null_tables=null_tables, z=z, z_convention=Z_CONVENTION if z is not None else None,
               p=p, gates=gates,
               seconds=round(time.time() - t0, 1))
    path = os.path.join(a.out, f'fit_object-{a.mode}-b{a.budget}-s{a.seed}.json')
    json.dump(out, open(path, 'w'), indent=1)

    print()
    print(f'letters {len(letters)}  budget {a.budget}  nulls {a.nulls}')
    print(f'object objective {obj_arm["objective"]:.4f}')
    print(f'fitted nulls     {", ".join(f"{x:.4f}" for x in null_objs)}')
    if null_objs:
        print(f'mean {np.mean(null_objs):.4f}  sd {np.std(null_objs, ddof=1) if a.nulls > 1 else float("nan"):.4f}')
        print(f'z {z:.2f} [{Z_CONVENTION}]   p {p:.3f}   p floor at {a.nulls} nulls {1.0/(1.0+a.nulls):.3f}')
    for k, v in gates.items():
        if k.endswith('_pass'):
            note = f' (z convention: {Z_CONVENTION})' if k == 'G4_separation_pass' else ''
            label = 'UNEVALUABLE' if v is None else ('PASS' if v else 'FAIL')
            print(f'  {k}: {label}{note}')
    print(f'wrote {path}')
    return 0 if all(v for k, v in gates.items() if k.endswith('_pass')) else 1


if __name__ == '__main__':
    sys.exit(main())
