import numpy as np, sys, json
sys.path.insert(0,'.')
import bench, fit, diagnose
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment

g=fit.glyph_set('../data/glyphs/Phoenician.npz'); g2=[(cp,diagnose.renorm(m)) for cp,m in g]
gp,ge=fit.prep(g2,128); frames=bench.orientations()
def shadow_set(p):
    S=bench.surface(p); ms=[diagnose.renorm(bench.raster(*bench.project(S,frames[k]),128)) for k in range(27)]
    sp=np.array([bench.points_of(m) for m in ms]); se=[distance_transform_edt(~m).astype(np.float32) for m in ms]
    return ms,sp,se
def mins(sp,se):
    D=bench.chamfer_matrix(gp,ge,sp,se)   # (27, n)
    return D.min(0)
rng=np.random.default_rng(4); N=200
rand=np.zeros((N,len(g)))
for i in range(N):
    p=np.zeros(19)
    p[0:2]=rng.normal(0,0.6,2); p[2:4]=rng.normal(0,0.6,2)
    p[4:8]=rng.normal(0,0.35,4); p[8:12]=rng.normal(0,0.2,4)
    p[12]=rng.uniform(0.4,0.8); p[13]=rng.uniform(-0.4,0.6); p[14]=rng.uniform(-1.5,1.5); p[15]=1.0
    ms,sp,se=shadow_set(p); rand[i]=mins(sp,se)
print("random family: %d objects, median min-distance %.2f"%(N,np.median(rand)))
def report(name, p):
    ms,sp,se=shadow_set(p); D=bench.chamfer_matrix(gp,ge,sp,se); r,c=linear_sum_assignment(D)
    own=D[r,c]; top1=float((D[r,c]==D.min(0)[c]).mean())
    z=(rand.mean(0)-own)/rand.std(0)
    frac=float(np.mean(own<rand.mean(0)))
    print(f"{name}: top1 {top1:.3f}, mean z vs random family {np.mean(z):.2f}, fraction closer than random mean {frac:.2f}, median own {np.median(own):.2f}")
    return dict(top1=top1,z=float(np.mean(z)),frac=frac,own=[float(x) for x in own])
th=np.load('phoenician_theta.npy'); ms,sp,se=shadow_set(th)
fitted=report('fitted thin object', th)
fx=np.zeros(19); fx[0]=1.0; fx[3]=0.85; fx[4]=0.18; fx[5]=0.10; fx[6]=-0.12; fx[7]=0.06
fx[12]=0.55; fx[13]=0.25; fx[14]=0.9; fx[15]=1.0
fixed=report('fixed lobe object', fx)
json.dump({'random_median':float(np.median(rand)),'fitted':fitted,'fixed':fixed}, open('../working/phoenician/null_family.json','w'), indent=1)
