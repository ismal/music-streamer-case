"""Music streamer case: platform + front panel + hood (all mm). x = left>right seen from the front, y = front>back, z = up."""
from case_fit_tests import *          # board numbers and the mesh kit

# Display mounted ROTATED 180 degrees: pins on the left, so the encoder board can tuck behind its right edge.
D_VA = (D_W-D_VA[0]-D_VA[2], D_H-D_VA[1]-D_VA[3], D_VA[2], D_VA[3])
D_HOLES_X, D_HOLES_Y = tuple(D_W-x for x in D_HOLES_X[::-1]), tuple(D_H-y for y in D_HOLES_Y[::-1])

ENC_PCB_W, ENC_PCB_H, ENC_BODY = 24.2, 27.0, 9.0     # encoder board and depth from board to panel (measured by user)
ENC_LEFT, ENC_HOLE = 7.0, 7.1                        # knob centre to display PCB edge (metal body measured 12 x 12.8, so at most +-6.4); hole for 6.7 mm thread
HWALL, HTOP, GAP, DEPTH = 2.4, 2.4, 0.3, 80.0        # hood walls and top, hood-platform gap, depth
UP_W, UP_D, GROOVE_Y, GROOVE_T, GROOVE_D = 3.2, 7.5, 1.5, 2.8, 1.7      # grooved uprights that hold the front panel
DX = HWALL+GAP+UP_W+.5                               # display PCB left edge
WIN_R = DX+D_VA[0]+D_VA[2]+WINDOW_GAP                # right edge of the screen window
KNOB_X = DX+D_W+ENC_LEFT
W = 2*KNOB_X-WIN_R+HWALL+GAP                         # knob midway between the window and the inside of the hood wall
FL, DISP_TOP = 3.0, 0.5                              # platform thickness, display PCB below panel top
INNER = HTOP-FL+.8+2*DISP_TOP+2*D_VA[1]+D_VA[3]      # inside height: makes the case equally high above and below the window
ZTOP = FL+INNER
PX0, PX1 = HWALL+GAP, W-HWALL-GAP                    # platform left / right edge
P_X = PX0+UP_W-GROOVE_D+.25; P_W, P_H = W-2*P_X, INNER-.4               # front panel
DISP_X = DX-P_X                                      # display PCB from panel left
ENC_X = KNOB_X-P_X
ENC_TOP = DISP_TOP+D_VA[1]+D_VA[3]/2                 # knob level with middle of the picture
WALL_IN = 3.6                                         # optical body (4.5 past the PCB edge) ends inside the back panel, behind its outer 1 mm
TAB_Z, TAB_HOLE = 15.8, 3.4                           # screw hole for the tab of the optical connector: height above the GLA PCB (measured by user), diameter for M3
OPT_SQ, OPT_Z = 10.0, 5.5                             # square optical opening, its centre above the GLA PCB
GX, GY = W-62.5, DEPTH-WALL_T-WALL_IN                                     # GLA left edge, back edge
S3_X, S3_Z, S3_T, S3_PARTS = 30.0, FL+8, 1.6, 3.2                       # YD-ESP32-23 upside down, resting on can and USB shells
S3B = DEPTH-WALL_T-.5; S3F = S3B-57                                     # back / front edge of its main PCB
USB_SLOT, USB_PLUG = (22.4, 3.9), (27.0, 9.0)
HPOSTS = [(7.2, 36), (W-7.2, 36), (7.2, DEPTH-16), (W-7.2, DEPTH-16)]           # hood posts = screw positions
HPOST_D, PAD, SCREW_HOLE, HEAD_D, HEAD_H = 6.5, 1.5, 3.4, 6.6, 2.2

# ---- snap arms for the ESP32: flat springs that lie in floor slots, hooks click over the antenna edges (18 mm wide, no pins there) ----
ARM_IN, ARM_T, ARM_BACK, HOOK_X, SIDE_X = 14.4, 1.8, S3F+19.5, 8.0, 9.3   # from board centre: arm inside, thickness, root, hook tip, finger side
F0, F1, ARM_H, OPEN = S3F-4.4, S3F-.4, 12.4, SIDE_X-8.0                    # finger front/back, arm height, how far it must open
def side(sgn, pts): return [(S3_X+sgn*x, v) for x, v in pts]
SLOTS = [side(k, [(ARM_IN+ARM_T+1.7, F0-.6), (SIDE_X-.5, F0-.6), (SIDE_X-.5, F1+.6), (ARM_IN-.6, F1+.6), (ARM_IN-.6, ARM_BACK), (ARM_IN+ARM_T+1.7, ARM_BACK)]) for k in (-1, 1)]
def cuboid(b, holes=()): return extrude(rect(b[0], b[2], b[1]-b[0], b[3]-b[2]), list(holes), b[4], b[5])

# ---- platform: floor, back panel, uprights, board mounts ----
plate = rect(PX0, 0, PX1-PX0, DEPTH)
platform = extrude(plate, SLOTS+[circle(*p, HEAD_D) for p in HPOSTS], 0, HEAD_H) + extrude(plate, SLOTS+[circle(*p, SCREW_HOLE) for p in HPOSTS], HEAD_H-.05, FL)
PADS = {f"pad {i+1}": (max(PX0, x-5), min(PX1, x+4.6), y-4.4, y+4.4, FL-.05, FL+PAD) for i, (x, y) in enumerate(HPOSTS)}
for (n, b), p in zip(PADS.items(), HPOSTS): platform += cuboid(b, [circle(*p, SCREW_HOLE)])
g0, g1, web = GROOVE_Y, GROOVE_Y+GROOVE_T, UP_W-GROOVE_D
up = [(PX0, 0), (PX0+UP_W, 0), (PX0+UP_W, g0), (PX0+web, g0), (PX0+web, g1), (PX0+UP_W, g1), (PX0+UP_W, UP_D), (PX0, UP_D)]
platform += extrude(up, [], FL-.05, ZTOP-.3) + extrude([(W-x, y) for x, y in up], [], FL-.05, ZTOP-.3)
gz = FL+STANDOFF+S; rest = S3_Z-S3_PARTS; usb_z = S3_Z-S3_PARTS/2
opt = [(GX+G+a, gz+b) for a, b in [(-6.3-OPT_GAP, -.3), (6.3+OPT_GAP, -.3), (6.3+OPT_GAP, 10+OPT_GAP),
       (3.3+OPT_GAP, N+OPT_GAP), (-3.3-OPT_GAP, N+OPT_GAP), (-6.3-OPT_GAP, 10+OPT_GAP)]]
opt_sq = rect(GX+G-OPT_SQ/2, gz+OPT_Z-OPT_SQ/2, OPT_SQ, OPT_SQ)
def back(y0, y1, size, z, opt, more=()):
    return extrude(rect(PX0, 0, PX1-PX0, ZTOP-.3), [opt, circle(GX+H, gz+Q, COAX_HOLE_D), rect(S3_X-size[0]/2, z-size[1]/2, *size), *more], y0, y1, axis="y")
platform += back(DEPTH-WALL_T, DEPTH-.95, USB_SLOT, rest-.3+USB_SLOT[1]/2, opt) + back(DEPTH-1, DEPTH, USB_PLUG, usb_z, opt_sq, [circle(GX+G, gz+TAB_Z, TAB_HOLE)])
gla_posts = [(GX+C, GY-D), (GX+L_, GY-B+M), (GX+A-L_, GY-B+M)]
for p in gla_posts: platform += extrude(circle(*p, G_POST_D), [circle(*p, G_PILOT_D, 32)], FL-.05, FL+STANDOFF)
z0, zb = FL-.05, DEPTH-WALL_T+.05
MOUNTS = {
 "S3h can pad": (S3_X-7.5, S3_X+7.5, S3F+.2, S3F+16.5, z0, rest), "S3h USB pad": (S3_X-10, S3_X+10, S3B-8, zb, z0, rest),
 "S3h antenna leg": (S3_X-8.5, S3_X+8.5, S3F-9.5, S3F-7.5, z0, S3_Z-1), "S3h antenna bar": (S3_X-8.5, S3_X+8.5, S3F-9.5, S3F-1, FL+3, S3_Z-1),
 "S3h bar link": (S3_X-7.5, S3_X+7.5, S3F-1.05, S3F+.5, FL+3, rest),
 "S3h rail L": (S3_X-16.4, S3_X-14.4, ARM_BACK, zb, z0, S3_Z+1.4), "S3h rail R": (S3_X+14.4, S3_X+16.4, ARM_BACK, zb, z0, S3_Z+1.4),
 "brace 1": (50, 52.5, DEPTH-14, zb, z0, 32), "brace 2": (GX-4.7, GX-2.2, DEPTH-14, zb, z0, 32),
 "brace L": (PX0, PX0+2.5, DEPTH-11.4, zb, z0, 32), "brace R": (PX1-2.5, PX1, DEPTH-11.4, zb, z0, 32)}
for b in MOUNTS.values(): platform += cuboid(b)
SNAPS = {}
hz = S3_Z+.15                                                            # hook underside, just above the antenna board
for n, k in (("L", -1), ("R", 1)):
    xs = sorted((S3_X+k*ARM_IN, S3_X+k*(ARM_IN+ARM_T)))
    SNAPS["snap arm "+n] = (*xs, F0, ARM_BACK+1, 0, ARM_H); platform += cuboid(SNAPS["snap arm "+n])
    prof = side(k, [(ARM_IN+ARM_T, 0), (SIDE_X, 0), (SIDE_X, hz), (HOOK_X, hz), (HOOK_X, hz+.8), (HOOK_X+2, hz+2.8), (ARM_IN-1.2, hz+2.8), (ARM_IN-1.2, hz+6), (ARM_IN+ARM_T, hz+6)])
    platform += extrude(prof, [], F0, F1, axis="y")
    a = lambda u, v: sorted((S3_X+k*u, S3_X+k*v))
    SNAPS["snap finger "+n] = (*a(SIDE_X, ARM_IN+ARM_T), F0, F1, 0, hz+2.8); SNAPS["snap hook "+n] = (*a(HOOK_X, SIDE_X), F0, F1, hz, hz+2.8)
    SNAPS["snap tab "+n] = (*a(ARM_IN-1.2, ARM_IN+ARM_T), F0, F1, hz, hz+6)

# ---- front panel (printed face down, mirrored in x) ----
mx = lambda x: P_W-x
vx, vt, vw, vh = D_VA; w = WINDOW_GAP
win = rect(mx(DISP_X+vx+vw)-w, P_H-DISP_TOP-vt-vh-w, vw+2*w, vh+2*w)
knob = circle(mx(ENC_X), P_H-ENC_TOP, ENC_HOLE)
dposts = [(mx(DISP_X+x), P_H-DISP_TOP-y) for x in D_HOLES_X for y in D_HOLES_Y]
front = extrude(rect(0, 0, P_W, P_H), [win, knob], 0, 1.0)
front += extrude(rect(0, 0, P_W, P_H), [win, knob]+[circle(*p, D_PILOT_D, 32) for p in dposts], .95, PANEL_T)
for p in dposts: front += extrude(circle(*p, D_POST_D), [circle(*p, D_PILOT_D, 32)], PANEL_T-.05, PANEL_T+D_FRAME_THICK+.2)

# ---- hood: top + both sides, posts hang down to the pads (in case position; saved upside down for printing) ----
slots = [rect(S3_X-13.7+i*5, 34, 2.4, 32) for i in range(6)] + [rect(GX+12+i*5, 34, 2.4, 32) for i in range(6)]
hood = extrude(rect(0, 0, W, DEPTH), slots, ZTOP, ZTOP+HTOP)
HOOD = {"hood top": (0, W, 0, DEPTH, ZTOP, ZTOP+HTOP), "hood left": (0, HWALL, 0, DEPTH, 0, ZTOP+.05), "hood right": (W-HWALL, W, 0, DEPTH, 0, ZTOP+.05)}
hood += cuboid(HOOD["hood left"]) + cuboid(HOOD["hood right"])
HOOD["hood rib"] = (15, W-15, DEPTH-4.6, DEPTH-2.3, ZTOP-2, ZTOP+.05); hood += cuboid(HOOD["hood rib"])     # steadies the back panel
pb = FL+PAD
for i, p in enumerate(HPOSTS):
    hood += extrude(circle(*p, HPOST_D), [circle(*p, G_PILOT_D, 32)], pb, pb+12) + extrude(circle(*p, HPOST_D), [], pb+11.95, ZTOP+.05)
    xw = (HWALL-.05, p[0]-2.5) if p[0] < W/2 else (p[0]+2.5, W-HWALL+.05)     # web joining post and side wall
    hood += cuboid((*xw, p[1]-2, p[1]+2, pb, ZTOP+.05)); HOOD[f"hood post web {i+1}"] = (*xw, p[1]-2, p[1]+2, pb, ZTOP)
    r_ = HPOST_D/2; HOOD[f"hood post {i+1}"] = (p[0]-r_, p[0]+r_, p[1]-r_, p[1]+r_, pb, ZTOP)
hood_print = [tuple((x, DEPTH-y, ZTOP+HTOP-z) for x, y, z in t) for t in hood]          # turned over: top on the print bed

# ---- space taken by the parts: x0,x1, y0,y1, z0,z1 ----
py = GROOVE_Y+.15; dx, dz = P_X+DISP_X, FL+P_H-DISP_TOP; pcb_y = py+PANEL_T+D_FRAME_THICK+.2
ex, ez = P_X+ENC_X, FL+P_H-ENC_TOP; ey = py+PANEL_T+ENC_BODY
PARTS = {
 "display PCB": (dx, dx+D_W, pcb_y, pcb_y+1, dz-D_H, dz), "display frame": (dx+6, dx+95.5, py+PANEL_T+.05, pcb_y, dz-32.1, dz-2.3),
 "display back parts": (dx+7.5, dx+91.5, pcb_y+1, pcb_y+3.5, dz-D_H+2, dz-2), "display plugs": (dx+.5, dx+5.6, pcb_y+1, pcb_y+17.5, dz-26.7, dz-6.7),
 "display screw heads": (dx+D_HOLES_X[1]-2.4, dx+D_HOLES_X[1]+2.4, pcb_y+1, pcb_y+3, dz-33.4, dz-28.6),
 "encoder body": (ex-6.4, ex+6.4, py+PANEL_T, ey, ez-6.4, ez+6.4), "encoder PCB": (ex-ENC_PCB_W/2, ex+ENC_PCB_W/2, ey, ey+1.6, ez-ENC_PCB_H/2, ez+ENC_PCB_H/2),
 "encoder plugs": (ex-6.5, ex+6.5, ey+1.6, ey+18.1, ez+ENC_PCB_H/2-3, ez+ENC_PCB_H/2),   # pins at the TOP; at the bottom they would hit the GLA board
 "GLA PCB": (GX, GX+A, GY-B, GY, gz-S, gz), "GLA optical": (GX+4.2, GX+16.8, GY-9.5, GY+4.5, gz, gz+N),
 "GLA coax": (GX+28.5, GX+42.5, GY-11, GY+2.5, gz, gz+12), "GLA coax barrel": (GX+31.25, GX+39.75, GY+2.5, GY+10.5, gz+1.25, gz+9.75),
 "GLA plug+cable": (GX+23.5, GX+38.5, GY-B+1.5, GY-B+7, gz, gz+16),
 "S3 PCB": (S3_X-14, S3_X+14, S3F, S3B, S3_Z, S3_Z+S3_T), "S3 antenna": (S3_X-9, S3_X+9, S3F-6.5, S3F, S3_Z-.8, S3_Z),
 "S3 can": (S3_X-8, S3_X+8, S3F+.3, S3F+18, rest, S3_Z), "S3 small parts": (S3_X-10, S3_X+10, S3F+18, S3B-8.5, S3_Z-2.2, S3_Z),
 "S3 USB": (S3_X-10.6, S3_X+10.6, S3B-7, S3B+1.5, rest, S3_Z), "S3 solder L": (S3_X-13.9, S3_X-11.5, S3F+1, S3B-1, S3_Z-1.6, S3_Z), "S3 solder R": (S3_X+11.5, S3_X+13.9, S3F+1, S3B-1, S3_Z-1.6, S3_Z),
 "S3 plugs L": (S3_X-14, S3_X-11.4, S3F+.5, S3B-.5, S3_Z+S3_T, S3_Z+S3_T+16.5), "S3 plugs R": (S3_X+11.4, S3_X+14, S3F+.5, S3B-.5, S3_Z+S3_T, S3_Z+S3_T+16.5)}
PLATFORM = {"floor": (PX0, PX1, 0, DEPTH, 0, FL), "back panel": (PX0, PX1, DEPTH-WALL_T, DEPTH, 0, ZTOP-.3), **PADS, **MOUNTS, **SNAPS,
 "upright L": (PX0, PX0+UP_W, 0, UP_D, FL, ZTOP-.3), "upright R": (PX1-UP_W, PX1, 0, UP_D, FL, ZTOP-.3),
 **{f"GLA post {i+1}": (p[0]-3.25, p[0]+3.25, p[1]-3.25, p[1]+3.25, FL, FL+STANDOFF) for i, p in enumerate(gla_posts)}}
def clash(a, b, m=0): return all(a[i]-m < b[i+1]-1e-6 and b[i]-m < a[i+1]-1e-6 for i in (0, 2, 4))

if __name__ == "__main__":
    save("case_platform.stl", platform); save("case_front_panel.stl", front); save("case_hood.stl", hood_print)
    fam = lambda n: n.split()[0].rstrip("h")
    P = list(PARTS.items())
    pairs = [(a, b) for i, a in enumerate(P) for b in P[i+1:] if fam(a[0]) != fam(b[0])] + [(a, b) for a in P for b in PLATFORM.items()]
    for (n1, a), (n2, b) in pairs:
        if clash(a, b): print("  touches:", n1, "/", n2)
        elif fam(n1) != fam(n2) and clash(a, b, .8): print("  closer than 0.8 mm:", n1, "/", n2)
    # hood: nothing may stand in its way anywhere above its final position
    bad = [(h, n) for h, b in HOOD.items() for n, q in {**PARTS, **PLATFORM}.items() if clash((*b[:5], 200), q)]
    print("hood path blocked by:", bad or "nothing")
    print("optical body to outer layer of back panel", round(DEPTH-1-(GY+4.5), 2), "| coax barrel sticks out", round(GY+10.5-DEPTH, 2),
          "| square x", [round(min(q[0] for q in opt_sq)-GX-G, 2), round(max(q[0] for q in opt_sq)-GX-G, 2)], "z above PCB", [round(min(q[1] for q in opt_sq)-gz, 2), round(max(q[1] for q in opt_sq)-gz, 2)])
    side = min(abs(q[0]-b[1]) if q[0] >= b[1] else abs(b[0]-q[1]) for h, b in HOOD.items() if "post" in h for n, q in {**PARTS, **MOUNTS}.items()
               if q[2] < b[3] and b[2] < q[3] and (q[0] >= b[1]-1e-6 or b[0] >= q[1]-1e-6))
    print("smallest side gap at hood posts", round(side, 2), "| above DuPont plugs", round(ZTOP-(S3_Z+S3_T+16.5), 2), "| above optical", round(ZTOP-gz-N, 2))
    k = OPEN+.1; bent = {n: (b[0]+(-k if n[-1] == "L" else k), b[1]+(-k if n[-1] == "L" else k), *b[2:]) for n, b in SNAPS.items()}
    others = {**PARTS, **{n: b for n, b in {**PLATFORM, **HOOD}.items() if n not in SNAPS and n not in ("floor", "S3h rail L", "S3h rail R")}}
    print("snap arms bent open hit:", [(n, m) for n, b in bent.items() for m, q in others.items() if clash(b, q)] or "nothing")
    Lf = ARM_BACK-(F0+F1)/2; print("snap: opens", round(OPEN, 2), "mm, free length", round(Lf, 1), "| bending strain", round(150*ARM_T*OPEN/Lf**2, 2), "% | push per arm (PLA) about", round(3*2500*ARM_H*ARM_T**3/12*OPEN/Lf**3, 1), "N")
    print("encoder board room from shaft: left", "behind display", "right", round(W-HWALL-ex, 2), "up", round(ZTOP-ez, 2), "down", round(ez-FL, 2), "| knob centre to window", round(ex-WIN_R, 3), "to inside of hood wall", round(PX1-ex, 3), "to outside edge", round(W-ex, 3), "| closed size", round(W, 2), DEPTH, round(ZTOP+HTOP, 2))
    wb = FL+P_H-DISP_TOP-vt-vh-w; print("window: above", round(ZTOP+HTOP-(wb+vh+2*w), 2), "below", round(wb, 2))
    print("hood screw M3x10: thread in post", round(10-(FL-HEAD_H+PAD), 2), "of 12 | GLA M3x6: in post", round(6-S, 2), "of", STANDOFF, "| display M2.5x5: in panel", 5-1.0, "to", 5-1.6, "of", PANEL_T+D_FRAME_THICK+.2-1)
    print("knob centre from front panel left/top", round(ENC_X, 2), round(ENC_TOP, 2))
