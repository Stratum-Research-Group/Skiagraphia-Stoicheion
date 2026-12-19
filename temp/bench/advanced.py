import numpy as np, os, sys, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import distance_transform_edt
import bench, fit, audit

def basic(m, sm_, a, d, rank, cp, path):
    fig,ax=plt.subplots(1,3,figsize=(5.4,1.9))
    ax[0].imshow(m,cmap='gray'); ax[0].set_title(f"U+{cp:04X} rank {rank}",fontsize=6)
    ax[1].imshow(sm_[a],cmap='gray'); ax[1].set_title(f"shadow {a} d={d:.3f}",fontsize=6)
    ov=np.zeros((*m.shape,3)); ov[...,0]=m*0.8; ov[...,2]=sm_[a]*0.8
    ax[2].imshow(ov); ax[2].set_title("overlay",fontsize=6)
    for a_ in ax: a_.axis('off')
    fig.tight_layout(); fig.savefig(path,dpi=130); plt.close(fig)

def advanced(m, sh, cp, cover, dist, dist_abl, rank, rank_abl, coords, coords_label, path, run_idx=None, p=None):
    fig,ax=plt.subplots(1,4,figsize=(11,2.6))
    # 1 correspondence link diagram
    gp=bench.points_of(m,64); sp=bench.points_of(sh,64)
    ax[0].imshow(np.zeros_like(m),cmap='gray')
    ax[0].scatter(gp[:,1],gp[:,0],s=2,c='#2b6cb0')
    ax[0].scatter(sp[:,1],sp[:,0],s=2,c='#c05621')
    d2=((gp[:,None,:]-sp[None,:,:])**2).sum(-1)
    j=d2.argmin(1)
    for i in range(0,len(gp),2):
        ax[0].plot([gp[i,1],sp[j[i],1]],[gp[i,0],sp[j[i],0]],lw=0.25,c='0.6')
    ax[0].set_title('point correspondence, glyph to shadow',fontsize=6)
    # 2 ablation before/after
    ma=audit.ablate(m,*run_idx,p) if run_idx else m
    ax[1].imshow(m,cmap='gray'); ax[1].set_title(f"before: d {dist:.2f} rank {rank}",fontsize=6)
    ax[2].imshow(ma,cmap='gray'); ax[2].set_title(f"after: d {dist_abl:.2f} rank {rank_abl}",fontsize=6)
    # 3 runs, straight vs curved
    if p is not None:
        ax[3].imshow(m,cmap='gray',alpha=0.35)
        ang=audit.turning(p)
        for i,a_ in enumerate(ang):
            c='#c53030' if a_<8 else '#2b6cb0'
            ax[3].plot([p[i,1],p[(i+1)%len(p),1]],[p[i,0],p[(i+1)%len(p),0]],lw=1.4,c=c)
        if run_idx:
            s,L=run_idx[0],run_idx[1]
            idx=(np.arange(s,s+L))%len(p)
            ax[3].plot(p[idx,1],p[idx,0],lw=2.6,c='#38a169')
            ax[3].set_title(f"runs: straight {np.mean(ang<8)*100:.0f}%, matched run {L} pts",fontsize=6)
        else:
            ax[3].set_title('runs',fontsize=6)
    for a_ in ax: a_.axis('off')
    fig.tight_layout(); fig.savefig(path,dpi=130); plt.close(fig)

def set_planes(path, outdir, script, coords_pc, coords_mds, cps):
    fig,ax=plt.subplots(1,2,figsize=(7,3))
    for a_,co,t in ((ax[0],coords_pc,'descriptor PCA'),(ax[1],coords_mds,'chamfer MDS')):
        a_.scatter(co[:,0],co[:,1],s=22,c='#2b6cb0',alpha=0.75)
        for i,cp in enumerate(cps):
            a_.annotate(f"{cp:04X}",(co[i,0],co[i,1]),fontsize=4.5)
        a_.set_title(t,fontsize=7); a_.set_xlabel('1'); a_.set_ylabel('2')
    fig.tight_layout(); fig.savefig(os.path.join(outdir,'set_planes.png'),dpi=150); plt.close(fig)
