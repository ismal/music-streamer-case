"""Fit-test parts for the music streamer case (all mm). Edit the numbers, run again, get new STLs."""
import math, struct
from collections import Counter

# ---- Display: 16-pin 3.12" SSD1322, from the yxmicrodisplay drawing (seen from the FRONT, pins right) ----
D_W, D_H = 100.5, 33.5
D_HOLES_X, D_HOLES_Y = (2.25, 97.25), (2.5, 31.0)   # hole centres from left / from top (95 x 28.5 apart)
D_FRAME_THICK = 2.8                                 # black frame in front of the PCB
D_VA = (10.35, 4.4, 78.8, 21.2)                     # visible area: left, top, width, height
PANEL_W, PANEL_H, PANEL_T = 110, 40, 2.5
WINDOW_GAP = 0.3                                    # window larger than visible area, per side
D_POST_D, D_PILOT_D = 4.8, 2.0                      # M2.5 screw straight into plastic

# ---- GLA board, seen from above, connectors at the back. Letters = measurement sheet. ESTIMATES! ----
A = B = 50.0
C, D = 21.0, 10.0      # back hole
L_, M = 5.0, 5.0       # front holes, from side edge / front edge
G, H = 10.5, 35.5      # optical / coax centre from left edge
Q = 5.5                # coax centre above PCB
N = 20.0               # top of optical above PCB
S = 1.6                # PCB thickness
COAX_HOLE_D, OPT_GAP = 11.0, 0.8
FLOOR, STANDOFF, G_POST_D, G_PILOT_D = 2.0, 5.0, 6.5, 2.6   # M3 screw straight into plastic
WALL_IN, WALL_T, WALL_H = 3.2, 2.0, 32.0            # wall inner face is WALL_IN behind the PCB edge

# ---------------- small mesh kit: extrude polygons with holes ----------------
def area(p): return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))/2
def circle(x, y, d, n=64): return [(x+d/2*math.cos(2*math.pi*i/n), y+d/2*math.sin(2*math.pi*i/n)) for i in range(n)]
def rect(x, y, w, h): return [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]
def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
def segx(a, b, c, d):
    return cross(a, b, c)*cross(a, b, d) < -1e-12 and cross(c, d, a)*cross(c, d, b) < -1e-12
def triangulate(outer, holes):
    loop = outer if area(outer) > 0 else outer[::-1]
    holes = [h if area(h) < 0 else h[::-1] for h in holes]
    todo = sorted(holes, key=lambda h: -max(p[0] for p in h))
    while todo:                                                     # bridge each hole into the outline
        h = todo.pop(0); best = None
        edges = [(q[i-1], q[i]) for q in [loop, h]+todo for i in range(len(q))]
        for i, a in enumerate(loop):
            for j, b in enumerate(h):
                d = math.dist(a, b)
                if best is not None and d >= best[0]: continue
                pr, nx = loop[i-1], loop[(i+1) % len(loop)]           # bridge must start inside the corner at a
                s1, s2 = cross(pr, a, b) > 1e-9, cross(a, nx, b) > 1e-9
                if not ((s1 and s2) if cross(pr, a, nx) >= 0 else (s1 or s2)): continue
                if any(segx(a, b, *e) for e in edges): continue
                if any(v != a and v != b and abs(cross(a, b, v)) < 1e-9 and math.dist(a, v)+math.dist(v, b) < d+1e-9
                       for v, _ in edges): continue               # no corner may lie on the bridge
                best = (d, i, j)
        _, i, j = best
        loop = loop[:i+1]+h[j:]+h[:j+1]+loop[i:]
    idx, tris = list(range(len(loop))), []
    while len(idx) > 3:
        for k in range(len(idx)):
            a, b, c = (loop[idx[k-1]], loop[idx[k]], loop[idx[(k+1) % len(idx)]])
            if cross(a, b, c) <= 1e-10: continue
            if any(p not in (a, b, c) and cross(a, b, p) >= -1e-12 and cross(b, c, p) >= -1e-12 and cross(c, a, p) >= -1e-12
                   for p in (loop[m] for m in idx)): continue
            tris.append((a, b, c)); idx.pop(k); break
        else: raise RuntimeError("triangulation failed")
    tris.append(tuple(loop[m] for m in idx))
    return tris
def extrude(outer, holes, z0, z1, axis="z"):
    f = (lambda p, z: (p[0], p[1], z)) if axis == "z" else (lambda p, z: (p[0], z, p[1]))
    t = triangulate(outer, holes); out = []
    for a, b, c in t: out += [(f(a, z1), f(b, z1), f(c, z1)), (f(c, z0), f(b, z0), f(a, z0))]
    for q in [outer if area(outer) > 0 else outer[::-1]]+[h if area(h) < 0 else h[::-1] for h in holes]:
        for i in range(len(q)):
            a, b = q[i-1], q[i]; out += [(f(a, z0), f(b, z0), f(b, z1)), (f(a, z0), f(b, z1), f(a, z1))]
    if axis == "y": out = [t[::-1] for t in out]
    # checks: closed surface and exact volume
    e = Counter((t[i], t[(i+1) % 3]) for t in out for i in range(3))
    assert all(e[(b, a)] == n for (a, b), n in e.items()), "mesh not closed"
    vol = sum(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]) for a, b, c in out)/6
    want = (abs(area(outer))-sum(abs(area(h)) for h in holes))*(z1-z0)
    assert abs(vol-want) < 1e-3*want, (vol, want)
    return out
def save(name, tris):
    with open(name, "wb") as fh:
        fh.write(b"\0"*80+struct.pack("<I", len(tris)))
        for t in tris: fh.write(struct.pack("<12fH", 0, 0, 0, *[v for p in t for v in p], 0))
    lo, hi = zip(*[(min(p[i] for t in tris for p in t), max(p[i] for t in tris for p in t)) for i in range(3)])
    print(name, "size", [round(b-a, 2) for a, b in zip(lo, hi)], "triangles", len(tris))

# ---------------- part 1: front panel, printed face down (so mirrored in X) ----------------
px, ptop = (PANEL_W-D_W)/2, PANEL_H-(PANEL_H-D_H)/2
fx = lambda x: PANEL_W-(px+x)
wx, wt, ww, wh = D_VA; g = WINDOW_GAP
window = rect(fx(wx+ww)-g, ptop-wt-wh-g, ww+2*g, wh+2*g)
posts = [(fx(x), ptop-y) for x in D_HOLES_X for y in D_HOLES_Y]
plate = rect(0, 0, PANEL_W, PANEL_H)
panel = extrude(plate, [window], 0, 1.0)
panel += extrude(plate, [window]+[circle(*p, D_PILOT_D, 32) for p in posts], 0.95, PANEL_T)
for p in posts: panel += extrude(circle(*p, D_POST_D), [circle(*p, D_PILOT_D, 32)], PANEL_T-0.05, PANEL_T+D_FRAME_THICK+0.2)

# ---------------- part 2: GLA mount (x = from left edge, y = 0 at PCB back edge, back is +y) ----------------
yo = WALL_IN+WALL_T
mount = extrude(rect(-3, -B-3, A+6, B+3+yo), [], 0, FLOOR)
gholes = [(C, -D), (L_, -B+M), (A-L_, -B+M)]
for p in gholes: mount += extrude(circle(*p, G_POST_D), [circle(*p, G_PILOT_D, 32)], FLOOR-0.05, FLOOR+STANDOFF)
top = FLOOR+STANDOFF+S; o = OPT_GAP
opt = [(G-6.3-o, top-0.3), (G+6.3+o, top-0.3), (G+6.3+o, top+10+o), (G+3.3+o, top+N+o), (G-3.3-o, top+N+o), (G-6.3-o, top+10+o)]
mount += extrude(rect(-3, 0, A+6, WALL_H), [opt, circle(H, top+Q, COAX_HOLE_D)], WALL_IN, yo, axis="y")

if __name__ == "__main__":
    save("test1_front_panel.stl", panel); save("test2_gla_mount.stl", mount)
    print("window", [round(ww+2*g, 2), round(wh+2*g, 2)], "post-to-frame gap", round(2.75-D_POST_D/2, 2))
