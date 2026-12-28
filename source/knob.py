"""Knob for the EC11 encoder: 22 mm wide (as high as the screen window), grip ridges, marker line, recess that hides the nut.
Saved top down for printing. Four versions: D-shaped or toothed shaft, 20 or 15 mm shaft (17.5 or 12.5 mm in front of the panel)."""
import numpy as np
from case_fit_tests import save, triangulate
D, RIDGES, RIDGE_DEPTH, CHAMFER = 22.0, 40, 0.5, 1.4
MARK_W, MARK_D, MARK_IN = 1.6, 0.8, 4.0          # marker line: width, depth, start from the centre
NUT_D, NUT_H, GAP, TOP_T = 14.0, 3.5, 1.5, 2.5   # recess for nut and washer; space to the panel for the push; thickness above the shaft
BORE, FLAT, TOOTHED = 6.15, 4.65, 5.95           # 6.0 / 4.5 mm D-shaft and 6 mm toothed shaft, with room for printing
VERSIONS = {"D_long": (17.5, 9.0, "D"), "D_short": (12.5, 6.5, "D"), "toothed_long": (17.5, 9.0, "T"), "toothed_short": (12.5, 6.5, "T")}   # shaft in front of panel, shaped length
N = RIDGES*12; TH = 2*np.pi*np.arange(N)/N

def outer(r, ridge):                              # outline with ridges and the marker groove (at angle 0 = up on the case)
    q = r-ridge*RIDGE_DEPTH*(.5-.5*np.cos(RIDGES*TH)); a = np.abs((TH+np.pi) % (2*np.pi)-np.pi)
    return np.where(a*r < MARK_W/2, r-MARK_D, q)
def ring(rad, z): rad = np.broadcast_to(rad, N); return np.stack([rad*np.sin(TH), rad*np.cos(TH), np.full(N, z)], -1)
def dshape(): return np.minimum(BORE/2, np.where(np.cos(TH) < -1e-6, (FLAT-BORE/2)/np.maximum(-np.cos(TH), 1e-6), 9))
def loft(rings):                                  # closed skin through rings; first and last ring are closed to a centre point
    t = []
    for a, b in zip(rings, rings[1:]):
        a2, b2 = np.roll(a, -1, 0), np.roll(b, -1, 0); t += [np.stack([a, b, b2], 1), np.stack([a, b2, a2], 1)]
    for r, flip in ((rings[0], False), (rings[-1], True)):
        c = np.broadcast_to(r.mean(0)*[0, 0, 1], r.shape); n = np.roll(r, -1, 0); t.append(np.stack([c, n, r] if flip else [c, r, n], 1))
    t = np.concatenate(t); v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()/6
    return t if v > 0 else t[:, ::-1]
def make(shaft, shaped, kind):
    deep = shaft-GAP; H = deep+TOP_T; R = D/2; r_round = BORE/2+.05
    tip = dshape() if kind == "D" else np.full(N, TOOTHED/2); zc = H-MARK_D
    body = loft([ring(outer(R-(CHAMFER-MARK_D), 0), zc), ring(outer(R, 0), H-CHAMFER), ring(outer(R, 0), H-2.4), ring(outer(R, 1), H-3.0), ring(outer(R, 1), 2.4),
                 ring(outer(R, 0), 1.8), ring(outer(R, 0), .5), ring(outer(R-.5, 0), 0), ring(NUT_D/2, 0), ring(NUT_D/2, NUT_H), ring(r_round+.5, NUT_H), ring(r_round, NUT_H+.5),
                 ring(r_round, deep-shaped-.4), ring(tip, deep-shaped), ring(tip, deep)])
    def cap(r):                                   # top slice with the marker line cut out of it
        s = np.arcsin(MARK_W/2/r); th = np.linspace(s, 2*np.pi-s, 181); p = [(r*np.sin(a), r*np.cos(a)) for a in th]
        return p+[(-MARK_W/2, MARK_IN), (MARK_W/2, MARK_IN)]
    lo, hi = cap(R-(CHAMFER-MARK_D)), cap(R-CHAMFER); z0, m = zc-.05, len(lo)
    ccw = sum(lo[i][0]*lo[(i+1) % m][1]-lo[(i+1) % m][0]*lo[i][1] for i in range(m)) > 0
    if not ccw: lo, hi = lo[::-1], hi[::-1]
    t = []
    for p, z, up in ((lo, z0, False), (hi, H, True)):
        for tri in triangulate(p, []): q = [(*v, z) for v in tri]; t.append(q if up else q[::-1])
    for i in range(m):
        j = (i+1) % m; a, b, c_, d = (*lo[i], z0), (*lo[j], z0), (*hi[j], H), (*hi[i], H); t += [[a, b, c_], [a, c_, d]]
    return body, np.array(t, float), H, deep
def closed(t):
    v = np.round(t, 5).reshape(-1, 3); _, k = np.unique(v, axis=0, return_inverse=True); k = k.reshape(-1, 3)
    k = k[(k[:, 0] != k[:, 1]) & (k[:, 1] != k[:, 2]) & (k[:, 0] != k[:, 2])]; e = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]]); M = k.max()+1
    f, r = np.sort(e[:, 0]*M+e[:, 1]), np.sort(e[:, 1]*M+e[:, 0]); return bool(np.array_equal(f, r))
if __name__ == "__main__":
    for name, (shaft, shaped, kind) in VERSIONS.items():
        body, cap, H, deep = make(shaft, shaped, kind)
        vol = [np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()/6 for t in (body, cap)]
        t = np.concatenate([body, cap]); p = t*[1, -1, -1]+[0, 0, H]                             # turned over: top on the print bed
        save(f"knob_{name}.stl", [tuple(map(tuple, x)) for x in p])
        print(f"   closed: {closed(body)} {closed(cap)}, volume {vol[0]/1000:.2f} + {vol[1]/1000:.2f} cm3, height {H}, hole {deep} deep, sticks out {H+GAP} mm from the panel")
