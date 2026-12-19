import numpy as np, sys, json
sys.path.insert(0,'.')
import bench, fit, diagnose
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment
frames=bench.orientations()
g=fit.glyph_set('../data/glyphs/Phoenician.npz')
def resample(v,k=256):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    t=np.linspace(0,d[-1],k,endpoint=False)
    return np.stack([np.interp(t,d,v[:,0]),np.interp(t,d,v[:,1])],1)

def tf(m,k=128):
    p=resample(audit_contour(m),256)
    a=p-np.roll(p,1,axis=0); b=np.roll(p,-1,axis=0)-p
    ang=np.arctan2(b[:,1],b[:,0])-np.arctan2(a[:,1],a[:,0])
    ang=(ang+np.pi)%(2*np.pi)-np.pi
    th=np.cumsum(ang); th=th-th.mean()
    return np.interp(np.linspace(0,len(th)-1,k), np.arange(len(th)), th)
def audit_contour(m):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    cs=plt.contour(m.astype(float),[0.5]); best=None
    for p in cs.get_paths():
        v=p.vertices
        if best is None or len(v)>len(best): best=v
    plt.close('all'); return best
def tfd(a,b): return float(np.sqrt(np.mean((a-b)**2)))
def shset(p,res=128):
    S=bench.surface(p); ms=[diagnose.renorm(bench.raster(*bench.project(S,frames[k]),res)) for k in range(27)]
    return ms
GT=[tf(m) for _,m in g]
def score_object(p):
    ms=shset(p); ST=[tf(m) for m in ms]
    D=np.array([[tfd(gt,st) for st in ST] for gt in GT])   # (n,27)
    r,c=linear_sum_assignment(D); own=D[r,c]
    return D, own, float((D[r,c]==D.min(1)[r]).mean())
fx=np.zeros(19); fx[0]=1.0; fx[3]=0.85; fx[4]=0.18; fx[5]=0.10; fx[6]=-0.12; fx[7]=0.06
fx[12]=0.55; fx[13]=0.25; fx[14]=0.9; fx[15]=1.0
objs={'fixed lobe':fx,'bounded refit':np.load('phoenician_theta_bounded.npy')}
rng=np.random.default_rng(4); N=150
rand=[]
for i in range(N):
    p=np.zeros(19); p[0:4]=rng.normal(0,0.6,4); p[4:8]=rng.normal(0,0.35,4); p[8:12]=rng.normal(0,0.2,4)
    p[12]=rng.uniform(0.4,0.8); p[13]=rng.uniform(-0.4,0.6); p[14]=rng.uniform(-1.5,1.5); p[15]=1.0
    D,own,t1=score_object(p); rand.append(D.min(1))
rand=np.array(rand)
out={}
for k,p in objs.items():
    D,own,t1=score_object(p)
    z=(rand.mean(0)-own)/rand.std(0)
    # paired null: one random shadow, one comparison
    zs=[]
    for i in range(len(own)):
        d1=rand[rng.integers(0,N),i]; zs.append((d1-own[i])/rand[:,i].std())
    out[k]={'top1':t1,'z_min27':float(np.mean(z)),'z_paired':float(np.mean(zs)),
            'frac_beating_min27':float(np.mean(own<rand.mean(0)))}
    print(k, {kk:round(vv,3) for kk,vv in out[k].items()})
json.dump(out, open('../working/phoenician/turning_null.json','w'), indent=1)
