"""Small test print: ESP32 click holder + USB opening, and GLA ports + screw hole. Uses the geometry of streamer_case.py."""
import numpy as np
import streamer_case as c
from streamer_case import extrude, rect, circle, cuboid, save
D, T = c.DEPTH, c.WALL_T
# --- A: ESP32 click holder ---
AX0, AX1, AY0, AZ = c.S3_X-21, c.S3_X+21, c.S3F-11, 16.0
WINDOW = (c.S3_X-10, c.S3_X+10, c.S3F+20, c.S3B-11)                       # floor cut away to save time
a = extrude(rect(AX0, AY0, AX1-AX0, D-AY0), c.SLOTS+[rect(WINDOW[0], WINDOW[2], WINDOW[1]-WINDOW[0], WINDOW[3]-WINDOW[2])], 0, c.FL)
def usb(size, z): return rect(c.S3_X-size[0]/2, z-size[1]/2, *size)
def wall(x0, x1, h, y0, y1, holes): return extrude(rect(x0, 0, x1-x0, h), holes, y0, y1, axis="y")
a += wall(AX0, AX1, AZ, D-T, D-.95, [usb(c.USB_SLOT, c.rest-.3+c.USB_SLOT[1]/2)]) + wall(AX0, AX1, AZ, D-1, D, [usb(c.USB_PLUG, c.usb_z)])
for n, b in c.MOUNTS.items():
    if n.startswith("S3h"): a += cuboid(b)
snap_start = c.S3_X
hz = c.hz
for n, k in (("L", -1), ("R", 1)):
    a += cuboid(c.SNAPS["snap arm "+n])
    prof = c.side(k, [(c.ARM_IN+c.ARM_T, 0), (c.SIDE_X, 0), (c.SIDE_X, hz), (c.HOOK_X, hz), (c.HOOK_X, hz+.8), (c.HOOK_X+2, hz+2.8), (c.ARM_IN-1.2, hz+2.8), (c.ARM_IN-1.2, hz+6), (c.ARM_IN+c.ARM_T, hz+6)])
    a += extrude(prof, [], c.F0, c.F1, axis="y")
# --- B: GLA ports, screw hole and back post ---
BX0, BX1, BY0, BZ = c.GX-4.7, c.GX+46.5, c.GY-c.D-5, 33.0
b = extrude(rect(BX0, BY0, BX1-BX0, D-BY0), [], 0, c.FL)
coax = circle(c.GX+c.H, c.gz+c.Q, c.COAX_HOLE_D)
b += wall(BX0, BX1, BZ, D-T, D-.95, [c.opt, coax]) + wall(BX0, BX1, BZ, D-1, D, [c.opt_sq, coax, circle(c.GX+c.G, c.gz+c.TAB_Z, c.TAB_HOLE)])
b += extrude(circle(*c.gla_posts[0], c.G_POST_D), [circle(*c.gla_posts[0], c.G_PILOT_D, 32)], c.FL-.05, c.FL+c.STANDOFF)
b += cuboid(c.MOUNTS["brace 2"])
RIB = (c.GX+44, c.GX+46.5, D-14, D-T+.05, c.FL-.05, c.gz-c.S-.6); b += cuboid(RIB)      # extra stiffener below the GLA board
SHIFT = AX1+5-BX0
b_print = [tuple((x+SHIFT, y, z) for x, y, z in t) for t in b]

def inside(tris, P):
    """Point in union of closed solids: signed count of faces crossed going up."""
    t = np.array(tris, float); w = np.zeros(len(P), int)
    x, y = P[:, 0], P[:, 1]
    for A, B, C in t:
        d = (B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])
        if abs(d) < 1e-12: continue
        i = np.where((x >= min(A[0], B[0], C[0])) & (x <= max(A[0], B[0], C[0])) & (y >= min(A[1], B[1], C[1])) & (y <= max(A[1], B[1], C[1])))[0]
        if not len(i): continue
        u = ((x[i]-A[0])*(C[1]-A[1])-(y[i]-A[1])*(C[0]-A[0]))/d; v = ((B[0]-A[0])*(y[i]-A[1])-(B[1]-A[1])*(x[i]-A[0]))/d
        k = i[(u >= 0) & (v >= 0) & (u+v <= 1) & (A[2]+u*(B[2]-A[2])+v*(C[2]-A[2]) > P[i, 2])]
        w[k] += 1 if d > 0 else -1
    return w > 0

if __name__ == "__main__":
    save("test_ports_and_clips.stl", a+b_print)
    rng = np.random.default_rng(1); n = 150000
    for name, m, lo, hi, skip in [("ESP32 holder", a, (AX0, AY0, 0), (AX1, D, AZ+2), WINDOW), ("GLA ports", b, (BX0, BY0, 0), (BX1, D, BZ), RIB)]:
        P = rng.uniform(lo, hi, (n, 3)); keep = ~((P[:, 0] > skip[0]) & (P[:, 0] < skip[1]) & (P[:, 1] > skip[2]) & (P[:, 1] < skip[3]))
        if name.startswith("ESP32"): keep &= ~((P[:, 1] > D-T) & (P[:, 2] > AZ))          # panel is cut off at AZ
        P = P[keep]; q, r = inside(m, P), inside(c.platform, P); bad = q != r
        vol = q.mean()*np.prod(np.subtract(hi, lo))/1000
        print(f"{name}: {len(P)} points, {bad.sum()} differ from the platform; about {vol:.1f} cm3 if solid")
        if bad.any(): print("   differing region", P[bad].min(0).round(2), P[bad].max(0).round(2))
    hit = [n for n, q in c.PARTS.items() if n.split()[0] == "GLA" and c.clash(q, RIB)]; print("extra stiffener touches:", hit or "nothing")
