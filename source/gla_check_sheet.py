# GLA I2S TO COAX/OPT - measurement check sheet. A4, all page units in mm (prints 1:1).
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon

plt.rcParams["font.family"] = "DejaVu Sans"
MM = 1/25.4
fig = plt.figure(figsize=(210*MM, 297*MM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
PCB, DARK, METAL, RED, GREY = "#cfe8d5", "#4a4f55", "#d9c48f", "#c1121f", "#666666"

LET = "ABCDEFGHJKLMNPQRST"   # no I or O
V = dict(zip(range(1, 19), "50 50 21 10 40 3.5 10.5 35.5 4.5 10.5 5 5 20 5.5 5.5 8.5 1.6 ?".split()))
def tag(x, y, n, val=None):
    ax.text(x, y, f"{LET[n-1]} = {V[n]}", color=RED, fontsize=7.5, weight="bold",
            ha="center", va="center", zorder=9, bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=RED, lw=.6))
def arrow(p, q):
    ax.annotate("", xy=q, xytext=p, zorder=8,
                arrowprops=dict(arrowstyle="<|-|>", color=RED, lw=.9, shrinkA=0, shrinkB=0, mutation_scale=7))
def ext(p, q): ax.plot([p[0], q[0]], [p[1], q[1]], color=RED, lw=.45, zorder=7)
def hdim(x1, x2, y, n, val, y1=None, y2=None, tx=None, ty=None):
    if y1 is not None: ext((x1, y1), (x1, y))
    if y2 is not None: ext((x2, y2), (x2, y))
    arrow((x1, y), (x2, y)); tag((x1+x2)/2 if tx is None else tx, y if ty is None else ty, n, val)
def vdim(y1, y2, x, n, val, x1=None, x2=None, tx=None, ty=None):
    if x1 is not None: ext((x1, y1), (x, y1))
    if x2 is not None: ext((x2, y2), (x, y2))
    arrow((x, y1), (x, y2)); tag(x if tx is None else tx, (y1+y2)/2 if ty is None else ty, n, val)

ax.text(12, 287, "GLA  I2S TO COAX/OPT  -  measurement check sheet", fontsize=14, weight="bold")
ax.text(12, 281, "All values in mm. A and B are your own measurements; the rest are estimates from seller photos.", fontsize=8, color=GREY)

# ---------- 1. top view, 2:1 ----------
S, X0, Y0 = 2, 32, 238                       # X0 = left edge, Y0 = back edge on page
P = lambda x, y: (X0+S*x, Y0-S*y)            # board mm -> page
ax.text(12, 272, "View 1: top, parts facing you (drawn 2:1)", fontsize=10, weight="bold")
ax.add_patch(Rectangle(P(0, 50), 100, 100, fc=PCB, ec="black", lw=1.1))
ax.add_patch(Rectangle(P(4.2, 9.5), 12.6*S, 14*S, fc=DARK, ec="black", lw=.6))            # optical
ax.add_patch(Rectangle(P(28.5, 11), 14*S, 13.5*S, fc=DARK, ec="black", lw=.6))           # coax body
ax.add_patch(Rectangle(P(31.25, -2.5), 8.5*S, 8*S, fc=METAL, ec="black", lw=.6))         # coax barrel
ax.text(*P(10.5, 6), "OPTICAL", color="white", fontsize=6.5, ha="center", va="center")
ax.text(*P(35.5, 6), "COAX", color="white", fontsize=6.5, ha="center", va="center")
ax.add_patch(Rectangle(P(23.5, 32.5), 10*S, 5.3*S, fc="#8b9096", ec="black", lw=.5))
ax.text(*P(28.5, 29.9), "WM8805", fontsize=6, ha="center", va="center", color="white")
ax.add_patch(Rectangle(P(23.5, 48.3), 15*S, 5*S, fc="white", ec="black", lw=.6))
ax.text(*P(31, 45.8), "6-pin plug", fontsize=6, ha="center", va="center")
ax.text(*P(3, 24), "GLA", fontsize=8, rotation=-90, ha="center", va="center", color=GREY)
HOLES = [(21, 10), (5, 45), (45, 45)]
for h in HOLES:
    c = P(*h); ax.add_patch(Circle(c, 1.75*S, fc="white", ec="black", lw=.8))
    ax.plot([c[0]-5, c[0]+5], [c[1]]*2, color="black", lw=.35); ax.plot([c[0]]*2, [c[1]-5, c[1]+5], color="black", lw=.35)

L, R, T, B = X0, X0+100, Y0, Y0-100
hdim(L, P(10.5, 0)[0], 253, 7, None, T, P(0, -4.5)[1], tx=L-9)
hdim(L, P(35.5, 0)[0], 264, 8, None, T, P(0, -10.5)[1])
vdim(T, P(0, -4.5)[1], P(20.5, 0)[0], 9, None, None, P(16.8, 0)[0], tx=P(20.5, 0)[0]+8)
vdim(T, P(0, -10.5)[1], P(47, 0)[0], 10, None, None, P(39.75, 0)[0], tx=P(47, 0)[0]+9)
hdim(L, P(21, 0)[0], P(0, 17)[1], 3, None, None, P(0, 10)[1])
vdim(T, P(0, 10)[1], P(25.5, 0)[0], 4, None, None, P(21, 0)[0])
hdim(P(5, 0)[0], P(45, 0)[0], P(0, 38)[1], 5, None, P(0, 45)[1], P(0, 45)[1])
c = P(45, 45); ext((c[0]+2.5, c[1]-2.5), (c[0]+17, c[1]-15)); tag(c[0]+18, c[1]-16, 6)
hdim(L, R, B-14, 1, None, B, B)
vdim(B, T, L-13, 2, None, L, L)
vdim(B, P(0, 45)[1], R+6, 12, None, R, P(45, 0)[0], tx=R+12.5)
hdim(L, P(5, 0)[0], B-6, 11, None, None, P(0, 45)[1], tx=P(5, 0)[0]+7)

# ---------- 2. back view, 2:1 ----------
ZX, ZY = 32, 72                               # page position of board (its right edge), PCB top surface
Q = lambda x, z: (ZX+S*(50-x), ZY+S*z)        # mirrored: looking at the connectors
ax.text(12, 117, "View 2: back, looking into the connectors (drawn 2:1)", fontsize=10, weight="bold")
ax.add_patch(Rectangle((ZX, ZY-3.2), 100, 3.2, fc=PCB, ec="black", lw=1))
for x in (8, 13, 30, 40): ax.add_patch(Polygon([(Q(x, 0)[0]-1.6, ZY-3.2), (Q(x, 0)[0]+1.6, ZY-3.2), (Q(x, 0)[0], ZY-7)], fc="#aaaaaa", ec="black", lw=.4))
ax.add_patch(Polygon([Q(4.2, 0), Q(4.2, 10), Q(7.2, 19.7), Q(13.8, 19.7), Q(16.8, 10), Q(16.8, 0)], fc=DARK, ec="black", lw=.6))
ax.add_patch(Rectangle(Q(14.5, 1.5), 8*S, 8*S, fc="#262a2e", ec="white", lw=.6))
ax.add_patch(Circle(Q(10.5, 16.4), 1.6*S, fc="white", ec="black", lw=.5))
ax.add_patch(Rectangle(Q(42.5, 0), 14*S, 12*S, fc=DARK, ec="black", lw=.6))
ax.add_patch(Circle(Q(28.5, 13.7), 3*S, fc=DARK, ec="black", lw=.6)); ax.add_patch(Circle(Q(28.5, 13.7), 1.3*S, fc="white", ec="black", lw=.5))
ax.add_patch(Circle(Q(35.5, 5.5), 4.25*S, fc=METAL, ec="black", lw=.7)); ax.add_patch(Circle(Q(35.5, 5.5), 1.7*S, fc="#262a2e", ec="black", lw=.5))
for p in (Q(10.5, 5.5), Q(35.5, 5.5)): ax.plot(*p, "+", color="white", ms=7, mew=1)
ax.text(Q(35.5, 0)[0], ZY-10.5, "COAX", fontsize=7, ha="center"); ax.text(Q(10.5, 0)[0], ZY-10.5, "OPTICAL", fontsize=7, ha="center")
vdim(ZY, Q(0, 19.7)[1], ZX+109, 13, None, ZX+100, Q(7.2, 0)[0])
vdim(ZY, Q(0, 5.5)[1], ZX+72-9, 14, None, None, Q(10.5, 0)[0], tx=ZX+54.5)
vdim(ZY, Q(0, 5.5)[1], ZX+6, 15, None, None, Q(35.5, 0)[0], tx=ZX-3)
bx = Q(35.5, 0)[0]
hdim(bx-8.5, bx+8.5, ZY+30, 16, None, Q(0, 5.5)[1], Q(0, 5.5)[1], ty=ZY+34.5)
vdim(ZY-3.2, ZY, ZX-5, 17, None, ZX, ZX, tx=ZX-13)
vdim(ZY-7, ZY-3.2, ZX+109, 18, None, Q(8, 0)[0], ZX+100, tx=ZX+114.7, ty=ZY-5)

# ---------- table ----------
rows = [(1, "Board width", "50.0 (yours)"), (2, "Board depth", "50.0 (yours)"),
 (3, "Left edge > back hole centre", "21"), (4, "Back edge > back hole centre", "10"),
 (5, "Front holes, centre to centre", "40"), (6, "Hole diameter", "3.5"),
 (7, "Left edge > optical centre", "10.5"), (8, "Left edge > coax centre", "35.5"),
 (9, "Optical sticks out", "4.5"), (10, "Coax sticks out", "10.5"),
 (11, "Left edge > front hole centre", "5"), (12, "Front edge > front hole centre", "5"),
 (13, "PCB top > top of optical", "20"), (14, "PCB top > optical centre", "5.5"),
 (15, "PCB top > coax centre", "5.5"), (16, "Coax barrel diameter", "8.5"),
 (17, "PCB thickness", "1.6 (typical)"), (18, "Solder joints below PCB", "?")]
tx, ty, rh = 151, 262, 7.0
ax.text(tx, ty+5, "Expected", fontsize=7, weight="bold"); ax.text(tx+36, ty+5, "Measured", fontsize=7, weight="bold")
for i, (n, name, v) in enumerate(rows):
    y = ty - i*rh
    ax.plot([tx, tx+52], [y+3.3, y+3.3], color="#cccccc", lw=.5)
    ax.text(tx+2, y, LET[n-1], color=RED, fontsize=7.5, weight="bold", ha="center", va="center")
    ax.text(tx+6, y+1.3, name, fontsize=5.6, va="center"); ax.text(tx+6, y-1.5, v, fontsize=6.6, weight="bold", va="center")
    ax.plot([tx+37, tx+52], [y-2, y-2], color="black", lw=.5)

# ---------- 1:1 template ----------
ux, uy = 151, 62
ax.text(ux, uy+56, "View 3: real size (1:1)", fontsize=10, weight="bold")
ax.add_patch(Rectangle((ux, uy), 50, 50, fc="none", ec="black", lw=.7))
for hx, hy in HOLES:
    cx, cy = ux+hx, uy+50-hy
    ax.add_patch(Circle((cx, cy), 1.75, fc="none", ec="black", lw=.6))
    ax.plot([cx-3, cx+3], [cy, cy], color="black", lw=.3); ax.plot([cx, cx], [cy-3, cy+3], color="black", lw=.3)
for xx, t in ((10.5, "optical"), (35.5, "coax")):
    ax.plot([ux+xx]*2, [uy+46, uy+53], color=RED, lw=.6); ax.text(ux+xx+1, uy+47, t, fontsize=5.5, color=RED)
ax.text(ux+25, uy+22, "Lay the board here, parts up,\nconnectors to the top.\nHoles should line up.", fontsize=6, ha="center", va="center", color=GREY)
ax.plot([ux, ux+50], [uy-6, uy-6], color="black", lw=.8)
for k in range(6): ax.plot([ux+10*k]*2, [uy-7.2, uy-4.8], color="black", lw=.8)
ax.text(ux+25, uy-11, "This line must measure 50 mm on paper", fontsize=6, ha="center")

ax.text(12, 40, "How to use", fontsize=9, weight="bold")
ax.text(12, 35, "Print on A4 at 100% / \"Actual size\" (not \"Fit to page\"), then check the 50 mm line under View 3.\n"
        "Hole spacing (E): measure from the outer edge of one hole to the outer edge of the other, then subtract one hole diameter (F).\n"
        "Edge to hole centre (C, D, L, M): measure from the board edge to the near side of the hole, then add half the diameter.\n"
        "Most important for the case: G, H, N, P, Q and T.", fontsize=7.2, va="top", linespacing=1.6)
fig.savefig("gla_check_sheet.pdf"); fig.savefig("gla_check_sheet.png", dpi=170)
