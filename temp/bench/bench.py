"""Projection bench rebuilt from the paper's description.
Object: twisted tapered tube on a closed planar Fourier core, K=19 at m=3.
Projection: point light at 3.0 object diameters, screen below, perspective, silhouette.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt, binary_fill_holes, binary_closing, binary_erosion

M = 3
K = 4*M + 7          # 19
ASPECT = 0.38
N_ORI = 27
LIGHT_D = 3.0        # light distance in object diameters
RES_FIT, RES_SCORE = 64, 128
WINDOW = 2.2         # normalised half-width, same as the glyph pipeline

def orientations(n=N_ORI):
    """Fibonacci sphere, roll fixed at zero."""
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2*i/n)              # polar
    theta = np.pi * (1 + 5**0.5) * i        # azimuth
    z = np.cos(phi); r = np.sin(phi)
    dirs = np.stack([r*np.cos(theta), r*np.sin(theta), z], 1)
    out = []
    for d in dirs:
        d = d/np.linalg.norm(d)
        up = np.array([0,0,1.0])
        if abs(d@up) > 0.99: up = np.array([1.0,0,0])
        e1 = np.cross(up, d); e1 /= np.linalg.norm(e1)
        e2 = np.cross(d, e1)
        out.append(np.stack([e1, e2, d], 1))   # columns: view frame, no roll
    return np.array(out)

def core(t, p):
    """Closed planar Fourier core, harmonics 1..M, in the z=0 plane."""
    a = p[:4*M].reshape(M, 2, 2)   # harmonic, (cos,sin), (x,y)
    x = np.zeros_like(t); y = np.zeros_like(t)
    for k in range(1, M+1):
        x += a[k-1,0,0]*np.cos(k*t) + a[k-1,1,0]*np.sin(k*t)
        y += a[k-1,0,1]*np.cos(k*t) + a[k-1,1,1]*np.sin(k*t)
    return np.stack([x, y, np.zeros_like(x)], -1)

def surface(p, nt=160, nph=36):
    r0, taper, twist, scale = p[4*M:4*M+4]
    cx, cy, cz = p[4*M+4:4*M+7]
    t = np.linspace(0, 2*np.pi, nt, endpoint=False)
    ph = np.linspace(0, 2*np.pi, nph, endpoint=False)
    T, PH = np.meshgrid(t, ph, indexing='ij')
    T = T.ravel(); PH = PH.ravel()
    c = core(T, p)
    dc = core(T+1e-4, p) - core(T-1e-4, p)
    tang = dc/np.maximum(np.linalg.norm(dc, axis=1, keepdims=True), 1e-9)
    n1 = np.tile(np.array([0,0,1.0]), (T.size,1))
    n2 = np.cross(tang, n1); n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9)
    rad = r0*(1 + taper*(T/(2*np.pi) - 0.5))
    tw = twist*T
    e1 = np.cos(tw)[:,None]*n2 + np.sin(tw)[:,None]*n1
    e2 = -np.sin(tw)[:,None]*n2 + np.cos(tw)[:,None]*n1
    P = c + rad[:,None]*(np.cos(PH)[:,None]*e1 + ASPECT*np.sin(PH)[:,None]*e2)
    return P*scale + np.array([cx, cy, cz])

def project(P, frame):
    """frame: 3x3 with columns (e1,e2,view). Light on the +view side."""
    local = P @ frame                      # coordinates in the view frame
    # view axis is local[:,2]; object sits at 0, light above at LIGHT_D*diam
    diam = max(np.ptp(P[:,0]), np.ptp(P[:,1]), np.ptp(P[:,2])) or 1.0
    L = LIGHT_D*diam
    h = 0.52*L                              # screen below, magnification 1.52 at z=0
    z = local[:,2]
    denom = (L - z)
    denom = np.where(np.abs(denom) < 1e-6, 1e-6, denom)
    mag = (L + h)/denom
    return local[:,0]*mag, local[:,1]*mag

def raster(x, y, res, window=WINDOW, rms_norm=True):
    pts = np.stack([x, y], 1)
    c = pts.mean(0)
    rms = np.sqrt(((pts-c)**2).sum(1).mean())
    if rms <= 0: rms = 1.0
    q = (pts-c)/rms
    img = np.zeros((res,res), bool)
    g = ((q[:,0]/window + 1)*0.5*(res-1)).round().astype(int)
    h = ((q[:,1]/window + 1)*0.5*(res-1)).round().astype(int)
    ok = (g>=0)&(g<res)&(h>=0)&(h<res)
    img[h[ok], g[ok]] = True
    img = binary_closing(img, np.ones((3,3)), iterations=2)
    img = binary_fill_holes(img)
    return img

def boundary(mask):
    return mask & ~binary_erosion(mask, np.ones((3,3)))

def points_of(mask, k=96):
    ys, xs = np.nonzero(boundary(mask))
    if len(ys)==0:
        ys, xs = np.nonzero(mask)
    sel = np.linspace(0, len(ys)-1, k).astype(int)
    return np.stack([ys[sel], xs[sel]], 1).astype(np.int32)

def chamfer_matrix(pa, edts_a, pb, edts_b):
    """pa: points of set A (n,k,2); edts_b: list of EDTs for B."""
    out = np.zeros((len(edts_b), len(edts_a)), np.float32)
    for j, eb in enumerate(edts_b):
        d1 = eb[pa[:,:,0], pa[:,:,1]].mean(1)
        out[j] = d1
    for i, ea in enumerate(edts_a):
        d2 = ea[pb[:,:,0], pb[:,:,1]].mean(1)
        out[:, i] += d2
    return out/2.0
