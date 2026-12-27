"""Draws case_preview.png from the current streamer_case.py, with stand-ins for the boards."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from multiprocessing import Pool
import streamer_case as c
A = lambda t: np.array(t, float)
box = lambda b: A(c.cuboid(b))
def panel():
    T = A(c.front); return np.stack([c.P_X+c.P_W-T[...,0], c.py+T[...,2], c.FL+T[...,1]], -1)
def render(objs, elev, azim, W=800, H=560, near=None):
    e, a = np.radians([elev, azim]); f = -np.array([np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)])
    r = np.array([-np.sin(a), np.cos(a), 0]); u = np.cross(r, f); T = np.concatenate([o for o,_ in objs])
    col = np.concatenate([np.tile(k, (len(o),1)) for o,k in objs]); P = np.stack([T@r, T@u, T@f], -1)
    R = P.reshape(-1,3) if near is None else np.stack([A(near)@r, A(near)@u, A(near)@f], -1); lo, hi = R.min(0), R.max(0); s = min(W/(hi[0]-lo[0]), H/(hi[1]-lo[1]))*.94; m = (lo+hi)/2
    X, Y, Z = (P[...,0]-m[0])*s+W/2, H/2-(P[...,1]-m[1])*s, P[...,2]
    n = np.cross(T[:,1]-T[:,0], T[:,2]-T[:,0]); n /= np.linalg.norm(n,axis=1)[:,None]+1e-12
    L = -f+.7*u-.5*r; L /= np.linalg.norm(L); sh = .4+.6*np.abs(n@L); img = np.ones((H,W,3)); zb = np.full((H,W), np.inf)
    for x,y,z,k,q in zip(X,Y,Z,col,sh):
        x0,x1,y0,y1 = max(int(x.min()),0),min(int(x.max())+1,W-1),max(int(y.min()),0),min(int(y.max())+1,H-1)
        d = (y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        gx,gy = np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        a_ = ((y[1]-y[2])*(gx-x[2])+(x[2]-x[1])*(gy-y[2]))/d; b_ = ((y[2]-y[0])*(gx-x[2])+(x[0]-x[2])*(gy-y[2]))/d; w = 1-a_-b_
        zz = a_*z[0]+b_*z[1]+w*z[2]; ok = (a_>=-1e-6)&(b_>=-1e-6)&(w>=-1e-6)&(zz < zb[y0:y1+1,x0:x1+1])
        zb[y0:y1+1,x0:x1+1][ok] = zz[ok]; img[y0:y1+1,x0:x1+1][ok] = np.array(k)*q
    return img
PLAT, FRONT, HOOD = [.78,.82,.86], [.55,.75,.92], [.90,.86,.74]
def colour(n):
    if "plugs" in n or "cable" in n: return [.95,.75,.35]
    if n == "GLA PCB": return [.35,.70,.45]
    if n == "display PCB": return [.25,.5,.85]
    if "USB" in n or "barrel" in n or n == "S3 can": return [.85,.78,.55]
    if n.startswith("encoder"): return [.65,.45,.75]
    return [.28,.30,.34]
def view(i):
    mocks = [(box(b), colour(n)) for n, b in c.PARTS.items()]; ex, ez = c.ex, c.ez
    knob = [(A(c.extrude(c.circle(ex, ez, 6), [], -9, 4, axis="y")), [.7,.7,.7]), (A(c.extrude(c.circle(ex, ez, 15), [], -14, -1, axis="y")), [.25,.25,.28])]
    pl, fr, hd = (A(c.platform), PLAT), (panel(), FRONT), A(c.hood); al = [pl, fr]+mocks+knob
    return render(*[([*al, (hd+[0,0,58], HOOD)], 24, -62), ([*al, (hd, HOOD)], 6, -90), ([pl, fr, (hd, HOOD)]+mocks, 8, 96),
                    (al, 58, -78), ([pl], 48, -62), ([pl]+[m for m, n in zip(mocks, c.PARTS) if n.startswith("S3") and "plugs" not in n], 42, -58, 800, 560, [(x, y, z) for x in (10, 50) for y in (10, 46) for z in (2, 16)])][i])
if __name__ == "__main__":
    with Pool(6) as p: imgs = p.map(view, range(6))
    T = ["Hood lifts straight up", "Front, straight on", "Back", "Platform with all parts (orange = cable plugs)", "Bare platform", "Click holder: hooks hold the antenna end of the ESP32"]
    fig, ax = plt.subplots(3, 2, figsize=(14, 15.5))
    for a, im, t in zip(ax.flat, imgs, T): a.imshow(im); a.set_title(t, fontsize=13); a.axis("off")
    fig.tight_layout(); fig.savefig("case_preview.png", dpi=95)
