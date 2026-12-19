"""One general pipeline, parameterised by script. Same code and same gates for every set."""
import numpy as np, os, sys, json, csv, unicodedata
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt
from scipy.optimize import linear_sum_assignment
import bench, fit, audit, advanced

def set_analysis(g, Dset, cps, outdir):
    X=[]
    for cp,m in g:
        p=audit.resample(audit.contour_pts(m)); ang=audit.turning(p)
        edt=distance_transform_edt(m); hw=np.percentile(edt[m],75)
        X.append([float((ang>35).sum()), float(ang.mean()), float(ang.std()),
                  float((ang<8).mean()), float(hw), float(m.mean())])
    X=np.array(X); Z=(X-X.mean(0))/np.where(X.std(0)==0,1,X.std(0))
    U,S,Vt=np.linalg.svd(Z,full_matrices=False); PC=U[:,:2]*S[:2]; ev=S**2/(S**2).sum()
    n=len(g); J=np.eye(n)-np.ones((n,n))/n; B=-0.5*J@(np.asarray(Dset,float)**2)@J
    w,V=np.linalg.eigh(B); idx=np.argsort(w)[::-1][:2]
    MDS=V[:,idx]*np.sqrt(np.maximum(w[idx],0))
    pos=np.maximum(w,0); mds_share=pos/pos.sum() if pos.sum()>0 else pos
    # 5-NN script-free structure is meaningless within one script, so report separation
    # of each letter from the others: nearest-neighbour letter identity
    def nn_acc(co):
        d2=(co**2).sum(1)[:,None]+(co**2).sum(1)[None,:]-2*co@co.T; np.fill_diagonal(d2,np.inf)
        return float(np.median(np.sqrt(d2.min(1))))   # median nearest-neighbour distance
    advanced.set_planes(outdir, outdir, 'x', PC, MDS, cps)
    return {'pc_var':[float(x) for x in ev[:3]],'mds_share':[float(x) for x in mds_share[:3]],
            'median_nn_pc':nn_acc(PC),'median_nn_mds':nn_acc(MDS)}

def controls(g, sm, sp, se, cps, slug, rng):
    gp,ge=fit.prep(g,bench.RES_SCORE); D=bench.chamfer_matrix(gp,ge,sp,se)
    r,c=linear_sum_assignment(D); real=float((D[r,c]==D.min(0)[c]).mean())
    # positive: a shadow used as a glyph
    k=7; Dp=bench.chamfer_matrix(np.array([sp[k]]),[se[k]],sp,se)[:,0]
    pos={'distance':float(Dp[k]),'rank':int(np.where(np.argsort(Dp)==k)[0][0])+1}
    # negative: random closed curves, same point budget as the set
    cur=None
    if os.path.exists(f'{slug}_curves.npy'):
        cur=np.load(f'{slug}_curves.npy')
    else:
        # same point budget as the set: one random closed curve per letter
        rng2=np.random.default_rng(9); tmp=[]
        for _ in range(len(g)):
            t=np.linspace(0,2*np.pi,500,endpoint=False); r=np.ones_like(t)
            for k in (2,3,4,5): r+=rng2.normal(0,0.22)*np.cos(k*t+rng2.uniform(0,2*np.pi))
            r=np.abs(r); r/=r.max()
            m=bench.raster(r*np.cos(t), r*np.sin(t), bench.RES_SCORE)
            tmp.append(np.packbits(m))
        cur=np.array(tmp); np.save(f'{slug}_curves.npy', cur)
    neg=None
    if cur is not None:
        cm=[np.unpackbits(x)[:128*128].reshape(128,128).astype(bool) for x in cur]
        cp_=np.array([bench.points_of(m) for m in cm]); ce=[distance_transform_edt(~m).astype(np.float32) for m in cm]
        Dc=bench.chamfer_matrix(cp_,ce,sp,se); r2,c2=linear_sum_assignment(Dc)
        neg={'n':len(cm),'top1':float((Dc[r2,c2]==Dc.min(0)[c2]).mean())}
    sh=[]
    for _ in range(300):
        pi=rng.permutation(27)[:len(g)]; sh.append(float((D[pi,np.arange(len(g))]==D.min(0)).mean()))
    return {'top1':real,'positive':pos,'negative_random_curves':neg,
            'label_shuffle':{'mean':float(np.mean(sh)),'p95':float(np.percentile(sh,95))}}

def run(name, slug, budget=900, order_note=''):
    outdir=f'../working/{slug}'; os.makedirs(outdir, exist_ok=True); os.makedirs(f'{outdir}/letters', exist_ok=True)
    frames=bench.orientations()
    g=fit.glyph_set(f'../data/glyphs/{name}.npz')
    thf=f'{slug}_theta.npy'
    if os.path.exists(thf): th=np.load(thf); obj=float('nan')
    else:
        th,obj,_=fit.run(name,budget=budget,verbose=True); np.save(thf,th)
    sm,sp=fit.shadows(th,bench.RES_SCORE,frames)
    se=[distance_transform_edt(~m).astype(np.float32) for m in sm]
    gp,ge=fit.prep(g,bench.RES_SCORE); D=bench.chamfer_matrix(gp,ge,sp,se)
    r,c=linear_sum_assignment(D); assigned=dict(zip(c,r))
    rows=[]
    for i,(cp,m) in enumerate(g):
        d=D[:,i]; a=assigned[i]; rank=int(np.where(np.argsort(d)==a)[0][0])+1
        p=audit.resample(audit.contour_pts(m)); s,L,_=audit.longest_run(p)
        ma=audit.ablate(m,s,L,p)
        Da=bench.chamfer_matrix(np.array([bench.points_of(ma)]),[distance_transform_edt(~ma).astype(np.float32)],sp,se)[:,0]
        rank_a=int(np.where(np.argsort(Da)==a)[0][0])+1
        rows.append(dict(cp=cp,char=chr(cp),distance=float(d[a]),rank=rank,matched=int(rank==1),
            cover=float(L/len(p)),run_pts=int(L),ink_removed=float(1-ma.sum()/m.sum()),
            dist_ablated=float(Da[a]),rank_ablated=rank_a,delta=float(Da[a]-d[a]),assigned=int(a)))
        advanced.basic(m,sm,a,d[a],rank,cp,f'{outdir}/letters/{cp:04X}_basic.png')
        advanced.advanced(m,sm[a],cp,L/len(p),d[a],Da[a],rank,rank_a,None,None,
                          f'{outdir}/letters/{cp:04X}_advanced.png',run_idx=(s,L),p=p)
    with open(f'{outdir}/metrics.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump({'rows':rows},open(f'{outdir}/metrics.json','w'),indent=1)
    Dset=bench.chamfer_matrix(gp,ge,gp,ge).astype(np.float32)
    Dset=(Dset+Dset.T)/2.0
    cps=[cp for cp,_ in g]
    sa=set_analysis(g,Dset,cps,outdir)
    ctl=controls(g,sm,sp,se,cps,slug,np.random.default_rng(5))
    res={'script':name,'n':len(g),'matched':int(sum(x['matched'] for x in rows)),
         'top1':ctl['top1'],'fit_obj':obj,'set_analysis':sa,'controls':ctl,'rows':rows}
    json.dump(res,open(f'{outdir}/result.json','w'),indent=1)
    write_report(res, outdir, name)
    print(json.dumps({k:v for k,v in res.items() if k!='rows'},indent=1)[:700])
    return res

def write_report(res, outdir, name):
    rows=res['rows']; m=[x for x in rows if x['matched']]
    surv=[x for x in m if x['rank_ablated']==1]; died=[x for x in m if x['rank_ablated']!=1]
    sa=res['set_analysis']; ctl=res['controls']
    ink=[x['ink_removed'] for x in m] or [0]
    L=[]
    L.append(f"# {name} ({res['n']} letters)\n")
    L.append("Produced by the general pipeline (`bench/pipeline.py`). One typeface unless stated; the typeface confound is not removed.\n")
    L.append("## Result\n")
    L.append(f"Top-1 identification {len(m)} of {res['n']}, {res['top1']:.3f}. Label shuffle mean {ctl['label_shuffle']['mean']:.3f}, 95th percentile {ctl['label_shuffle']['p95']:.3f}.\n")
    L.append(f"Set descriptor PCA: first three components {', '.join(f'{x:.3f}' for x in sa['pc_var'])}. Set chamfer MDS: {', '.join(f'{x:.3f}' for x in sa['mds_share'])}. Median nearest-neighbour distance {sa['median_nn_pc']:.2f} in PCA, {sa['median_nn_mds']:.2f} in MDS.\n")
    L.append("## Controls\n")
    L.append(f"Positive: a shadow used as a glyph matches its own orientation at distance {ctl['positive']['distance']:.3f}, rank {ctl['positive']['rank']}.\n")
    neg=ctl['negative_random_curves']
    verdict = "Above the letters: the bench cannot tell this set from squiggles." if neg['top1'] >= res['top1'] else "Below the letters on this set."
    L.append(f"Negative, random closed curves at the same point budget: top-1 {neg['top1']:.3f} against the letters' {res['top1']:.3f}. {verdict}\n")
    L.append("## The ablation\n")
    L.append(f"Whole-stroke removal by skeleton branch extraction, ink removed {min(ink)*100:.0f} to {max(ink)*100:.0f} per cent. Of {len(m)} matches, {len(surv)} survive at rank 1 and {len(died)} fall back.\n")
    if died: L.append("Fell back: " + ", ".join(f"U+{x['cp']:04X}" for x in died) + ".\n")
    L.append("## Lineage\n")
    L.append("NOT ESTABLISHED in this item: no scholarly source has been checked for this set's descent or its letter correspondences, and they are not inferred from glyph similarity. The Unicode block and version are verifiable from the data.\n")
    L.append("## What this does not establish\n")
    L.append("Nothing about shape. One typeface unless stated, one draw, a rebuilt object family, no per-letter seed spread.\n")
    open(f'{outdir}/report.md','w').write("\n".join(L))

if __name__=='__main__':
    run(sys.argv[1],sys.argv[2])
