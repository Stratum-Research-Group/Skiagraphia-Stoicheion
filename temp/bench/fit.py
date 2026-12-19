import numpy as np, json, sys, time
from scipy.optimize import differential_evolution, linear_sum_assignment
from scipy.ndimage import distance_transform_edt
import bench

def glyph_set(path, res=bench.RES_SCORE):
    d=np.load(path)
    out=[]
    for i in range(len(d['r'])):
        if str(d['role'][i])!='primary': continue
        m=np.unpackbits(d['r'][i])[:res*res].reshape(res,res).astype(bool)
        out.append((int(d['cp'][i]), m))
    return out

def downsample(m, f=2):
    r=m.shape[0]//f
    return m.reshape(r,f,r,f).max(axis=(1,3))

def prep(glyphs, res):
    P=[]; E=[]
    for cp,m in glyphs:
        P.append(bench.points_of(m)); E.append(distance_transform_edt(~m).astype(np.float32))
    return np.array(P), E

def shadows(theta, res, frames):
    S=bench.surface(theta)
    out=[]; pts=[]
    for f in frames:
        x,y=bench.project(S,f)
        m=bench.raster(x,y,res)
        out.append(m); pts.append(bench.points_of(m))
    return out, np.array(pts)

def score(theta, frames, gp, ge, res, ret=False):
    sm, sp = shadows(theta, res, frames)
    se=[distance_transform_edt(~m).astype(np.float32) for m in sm]
    D=bench.chamfer_matrix(gp, ge, sp, se)          # (27, nletters)
    r,c=linear_sum_assignment(D)
    obj=float(D[r,c].mean())
    if not ret: return obj
    return obj, D, sm

def run(setname, budget=900, seed=0, res_fit=bench.RES_FIT, verbose=True):
    frames=bench.orientations()
    g=glyph_set(f'../data/glyphs/{setname}.npz')
    if res_fit!=bench.RES_SCORE:
        g=[(cp,downsample(m, bench.RES_SCORE//res_fit)) for cp,m in g]
    gp,ge=prep(g,res_fit)
    bounds=[(-1.5,1.5)]*(4*bench.M)+[(0.05,0.7),(-0.8,0.8),(-3.0,3.0),(0.5,2.0)]+[(-0.5,0.5)]*3
    popsize=4; maxiter=max(1,int(budget/(popsize*len(bounds))))
    t0=time.time(); nfev=[0]
    def f(x):
        nfev[0]+=1
        return score(x, frames, gp, ge, res_fit)
    r=differential_evolution(f, bounds, popsize=popsize, maxiter=maxiter, seed=seed,
                             polish=False, init='latinhypercube', tol=0, updating='immediate')
    if verbose: print(f"{setname}: nfev={nfev[0]} obj={r.fun:.4f} time={time.time()-t0:.0f}s", flush=True)
    return r.x, r.fun, nfev[0]
