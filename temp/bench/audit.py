import numpy as np, json, os, sys, csv
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt, binary_dilation
import bench, fit

def contour_pts(m):
    cs=plt.contour(m.astype(float),[0.5]); best=None
    for p in cs.get_paths():
        v=p.vertices
        if best is None or len(v)>len(best): best=v
    plt.close('all'); return best

def resample(v,k=256):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
    t=np.linspace(0,d[-1],k,endpoint=False)
    return np.stack([np.interp(t,d,v[:,0]),np.interp(t,d,v[:,1])],1)

def turning(p):
    a=p-np.roll(p,1,axis=0); b=np.roll(p,-1,axis=0)-p
    na=np.linalg.norm(a,axis=1); nb=np.linalg.norm(b,axis=1)
    ok=(na>1e-9)&(nb>1e-9)
    cos=np.clip((a*b).sum(1)/np.where(ok,na*nb,1),-1,1)
    return np.degrees(np.arccos(cos))[ok]

def longest_run(p, tol=0.02):
    n=len(p); span=max(np.ptp(p[:,0]),np.ptp(p[:,1])) or 1.0; tol=tol*span
    best=(0,0,0)
    for i in range(n):
        for L in range(max(1,best[1]), n//2+1):
            idx=(np.arange(i,i+L))%n
            q=p[idx]; a=q[0]; b=q[-1]
            ab=b-a; lab=np.linalg.norm(ab)
            if lab<1e-9: continue
            d=q-a
            dev=np.abs(ab[0]*d[:,1]-ab[1]*d[:,0])/lab
            if dev.max()<=tol:
                if L>best[1]: best=(i,L,L)
            else:
                break
    return best   # start, length, length

def corners(m):
    p=resample(contour_pts(m)); 
    a=p-np.roll(p,1,axis=0); b=np.roll(p,-1,axis=0)-p
    na=np.linalg.norm(a,axis=1); nb=np.linalg.norm(b,axis=1)
    ok=(na>1e-9)&(nb>1e-9)
    cos=np.clip((a*b).sum(1)/np.where(ok,na*nb,1),-1,1)
    ang=np.degrees(np.arccos(cos))[ok]
    return int((ang>35).sum())

def _thin(mask):
    m=mask.astype(np.uint8).copy()
    def nb(m):
        p=np.pad(m,1)
        P2=p[:-2,1:-1];P3=p[:-2,2:];P4=p[1:-1,2:];P5=p[2:,2:]
        P6=p[2:,1:-1];P7=p[2:,:-2];P8=p[1:-1,:-2];P9=p[:-2,:-2]
        B=P2+P3+P4+P5+P6+P7+P8+P9
        seq=[P2,P3,P4,P5,P6,P7,P8,P9,P2]
        A=sum(((seq[i]==0)&(seq[i+1]==1)).astype(np.uint8) for i in range(8))
        return B,A,(P2,P4,P6,P8)
    for _ in range(80):
        ch=False
        for step in (0,1):
            B,A,(P2,P4,P6,P8)=nb(m)
            if step==0: cond=(m==1)&(B>=2)&(B<=6)&(A==1)&((P2*P4*P6)==0)&((P4*P6*P8)==0)
            else: cond=(m==1)&(B>=2)&(B<=6)&(A==1)&((P2*P4*P8)==0)&((P2*P6*P8)==0)
            if cond.any(): m[cond]=0; ch=True
        if not ch: break
    return m.astype(bool)

def ablate(m, start, L, p):
    """Remove the whole stroke carrying the run. Skeletonise, walk the branch from the run's
    midpoint to its junctions, erase the ink within the stroke half-width of that branch."""
    sk=_thin(m)
    ys,xs=np.nonzero(sk)
    if len(ys)<5: return m
    mid=p[(start+L//2)%len(p)]
    d=(ys-mid[0])**2+(xs-mid[1])**2
    seed=int(np.argmin(d))
    S=set(zip(ys.tolist(),xs.tolist()))
    def neigh(pt):
        y,x=pt
        return [(y+dy,x+dx) for dy in (-1,0,1) for dx in (-1,0,1)
                if (dy,dx)!=(0,0) and (y+dy,x+dx) in S]
    start_pt=(ys[seed],xs[seed])
    branch={start_pt}; stack=[start_pt]
    while stack:
        cur=stack.pop()
        nbs=neigh(cur)
        if len(nbs)>2 and cur!=start_pt:      # junction: stop, keep the junction
            continue
        for nb_ in nbs:
            if nb_ not in branch:
                branch.add(nb_); stack.append(nb_)
    edt=distance_transform_edt(m)
    half=max(1.0,float(np.percentile(edt[m],75)))
    band=np.zeros_like(m)
    by=[b[0] for b in branch]; bx=[b[1] for b in branch]
    band[by,bx]=True
    band=binary_dilation(band, iterations=max(1,int(np.ceil(half*1.2))))
    return m & ~band

def run(setname, theta, outdir):
    os.makedirs(outdir, exist_ok=True); os.makedirs(os.path.join(outdir,'letters'), exist_ok=True)
    frames=bench.orientations()
    g=fit.glyph_set(f'../data/glyphs/{setname}.npz')
    gp,ge=fit.prep(g,bench.RES_SCORE)
    sm,sp=fit.shadows(theta,bench.RES_SCORE,frames)
    se=[distance_transform_edt(~m).astype(np.float32) for m in sm]
    D=bench.chamfer_matrix(gp,ge,sp,se)
    from scipy.optimize import linear_sum_assignment
    r,c=linear_sum_assignment(D)
    assigned=dict(zip(c,r))
    rows=[]
    for i,(cp,m) in enumerate(g):
        d=D[:,i]; order=np.argsort(d); a=assigned[i]
        rank=int(np.where(order==a)[0][0])+1
        p=resample(contour_pts(m))
        s,L,_=longest_run(p)
        cf=L/len(p)
        ma=ablate(m,s,L,p)
        # re-score the ablated glyph against the same shadows
        mpa=np.array([bench.points_of(ma)]); eda=[distance_transform_edt(~ma).astype(np.float32)]
        Da=bench.chamfer_matrix(mpa,eda,sp,se)[:,0]
        rank_a=int(np.where(np.argsort(Da)==a)[0][0])+1
        rows.append(dict(cp=cp, char=chr(cp), distance=float(d[a]), rank=rank, matched=int(rank==1),
                         cover_fraction=float(cf), run_len=int(L), corners=corners(m),
                         dist_ablated=float(Da[a]), rank_ablated=rank_a, delta_dist=float(Da[a]-d[a]),
                         assigned=int(a), ink=float(m.mean())))
        fig,ax=plt.subplots(1,3,figsize=(5.4,1.9))
        ax[0].imshow(m,cmap='gray'); ax[0].set_title(f"U+{cp:04X} rank {rank}",fontsize=6)
        ax[1].imshow(sm[a],cmap='gray'); ax[1].set_title(f"shadow {a} d={d[a]:.3f}",fontsize=6)
        ov=np.zeros((*m.shape,3)); ov[...,0]=m*0.8; ov[...,2]=sm[a]*0.8
        ax[2].imshow(ov); ax[2].set_title(f"cover {cf:.2f} ablated rank {rank_a}",fontsize=6)
        for a_ in ax: a_.axis('off')
        fig.tight_layout(); fig.savefig(os.path.join(outdir,'letters',f"{cp:04X}.png"),dpi=130); plt.close(fig)
    with open(os.path.join(outdir,'metrics.csv'),'w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows, D, assigned

if __name__=='__main__':
    name=sys.argv[1]; slug=sys.argv[2]
    th=np.load(f'{slug}_theta.npy')
    rows,D,assigned=run(name, th, f'../working/{slug}')
    matched=[r_ for r_ in rows if r_['matched']]
    print("letters",len(rows),"matched",len(matched))
    for r_ in rows: print(f"U+{r_['cp']:04X} {r_['char']} rank {r_['rank']:2d} d {r_['distance']:.3f} cover {r_['cover_fraction']:.2f} abl rank {r_['rank_ablated']:2d} d {r_['dist_ablated']:.3f}")
    json.dump({'rows':rows}, open(f'../working/{slug}/metrics.json','w'), indent=1)
