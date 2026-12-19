import numpy as np, sys, json
sys.path.insert(0,'.')
import bench, fit
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment

def renorm(m, res=128, window=2.2):
    """Re-centre and rescale a binary mask by its BOUNDARY points only, then re-rasterise."""
    b=bench.boundary(m); ys,xs=np.nonzero(b)
    if len(ys)<8: ys,xs=np.nonzero(m)
    pts=np.stack([ys,xs],1).astype(float)
    c=pts.mean(0); rms=np.sqrt(((pts-c)**2).sum(1).mean()) or 1.0
    q=(pts-c)/rms
    out=np.zeros((res,res),bool)
    gi=((q[:,0]/window+1)*0.5*(res-1)).round().astype(int)
    hi=((q[:,1]/window+1)*0.5*(res-1)).round().astype(int)
    ok=(gi>=0)&(gi<res)&(hi>=0)&(hi<res); out[gi[ok],hi[ok]]=True
    from scipy.ndimage import binary_closing, binary_fill_holes
    return binary_fill_holes(binary_closing(out,np.ones((3,3)),iterations=2))

th=np.load('phoenician_theta.npy'); frames=bench.orientations()
sm,sp=fit.shadows(th,bench.RES_SCORE,frames)
se=[distance_transform_edt(~m).astype(np.float32) for m in sm]
# geometry of the shadow set
Dss=bench.chamfer_matrix(sp,se,sp,se)
iu=np.triu_indices(27,1); pw=Dss[iu]
print("shadow set: mean pairwise chamfer %.2f, median %.2f, min %.2f, max %.2f"%(pw.mean(),np.median(pw),pw.min(),pw.max()))
nn=[np.sort(Dss[i])[1] for i in range(27)]
print("nearest-neighbour distance among shadows: median %.2f, max %.2f"%(np.median(nn),max(nn)))
print("distinct shadows within 10%% of another: %d of 27"%int((np.array(nn)<0.1*np.median(pw)).sum()))
g=fit.glyph_set('../data/glyphs/Phoenician.npz')
g2=[(cp,renorm(m)) for cp,m in g]
sm2=[renorm(m) for m in sm]
gp,ge=fit.prep(g2,128); sp2=np.array([bench.points_of(m) for m in sm2]); se2=[distance_transform_edt(~m).astype(np.float32) for m in sm2]
D=bench.chamfer_matrix(gp,ge,sp2,se2); r,c=linear_sum_assignment(D)
old=float((D[r,c]==D.min(0)[c]).mean())
used=len(set(r.tolist()))
print("corrected normalisation: top1 %.3f, distinct shadows used %d of 27"%(old,used))
# squiggle baseline per glyph: distance distribution of each glyph to 200 squiggles
rng=np.random.default_rng(21); sq=[]
for _ in range(200):
    t=np.linspace(0,2*np.pi,500,endpoint=False); rr=np.ones_like(t)
    for k in (2,3,4,5): rr+=rng.normal(0,0.22)*np.cos(k*t+rng.uniform(0,2*np.pi))
    rr=np.abs(rr); rr/=rr.max()
    sq.append(renorm(bench.raster(rr*np.cos(t),rr*np.sin(t),128)))
sqp=np.array([bench.points_of(m) for m in sq]); sqe=[distance_transform_edt(~m).astype(np.float32) for m in sq]
Dsq=bench.chamfer_matrix(gp,ge,sqp,sqe)   # (200, n)
z=[]
for i in range(len(g)):
    own=D[c.tolist().index(i) if i in c.tolist() else np.argmin(D[:,i]), i]
    mu=Dsq[:,i].mean(); sd=Dsq[:,i].std() or 1
    z.append((mu-own)/sd)
print("glyph vs squiggle: mean z of own shadow %.2f, fraction beating squiggle mean %.2f"%(np.mean(z), float(np.mean(np.array(z)>0))))
