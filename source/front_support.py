"""Glue-in support behind the front panel, both sides of the encoder. Fits the printed case (153.65 mm wide); changes no case part."""
import streamer_case as c
from streamer_case import extrude, save, clash
Y0 = c.GROOVE_Y+c.GROOVE_T                       # back face of the panel when it is pressed inward
COL_D, BASE_D, BASE_H = 7.5, 19.0, 3.0           # column depth, foot depth, foot thickness
IN, L_OUT, R_OUT = 7.6, 15.9, 16.5               # from knob centre: inner side of columns (metal body is +-6.4), outer sides
X0, X1, TOP = c.ex-L_OUT, c.PX1-c.UP_W-.1, c.ZTOP-2.2      # foot ends against the right upright of the platform
f = c.FL
u = [(X0, f), (X1, f), (X1, f+BASE_H), (c.ex+R_OUT, f+BASE_H), (c.ex+R_OUT, TOP), (c.ex+IN+1.5, TOP), (c.ex+IN, TOP-3), (c.ex+IN, f+BASE_H),
     (c.ex-IN, f+BASE_H), (c.ex-IN, TOP-3), (c.ex-IN-1.5, TOP), (X0, TOP)]
solid = extrude(u, [], Y0, Y0+COL_D, axis="y") + c.cuboid((X0, X1, Y0+COL_D-.05, Y0+BASE_D, f, f+BASE_H))
BOX = {"foot": (X0, X1, Y0, Y0+BASE_D, f, f+BASE_H), "column L": (X0, c.ex-IN, Y0, Y0+COL_D, f, TOP), "column R": (c.ex+IN, c.ex+R_OUT, Y0, Y0+COL_D, f, TOP)}
if __name__ == "__main__":
    save("front_support.stl", [tuple((x-X0, y-Y0, z-f) for x, y, z in t) for t in solid])
    gap = lambda a, b: sum(max(a[i]-b[i+1], b[i]-a[i+1], 0)**2 for i in (0, 2, 4))**.5
    O = {**c.PARTS, **c.HOOD, **{n: b for n, b in c.PLATFORM.items() if n != "floor"}}
    for n, b in BOX.items(): print(n, "nearest:", [(m, round(g, 2)) for g, m in sorted((gap(b, q), m) for m, q in O.items())[:4]])
    print("touches:", [(n, m) for n, b in BOX.items() for m, q in O.items() if clash(b, q)] or "nothing")
    on_panel = {m: (*q[:5], 200) for m, q in c.PARTS.items() if m.startswith(("display", "encoder"))}
    print("panel with screen and encoder lowered from above hits:", [(n, m) for n, b in BOX.items() for m, q in on_panel.items() if clash(b, q)] or "nothing")
    print("hood lowered hits:", [(n, m) for n, b in BOX.items() for m, q in c.HOOD.items() if clash(b, (*q[:5], 200))] or "nothing")
    F, L, E = 10.0, c.ez-f-BASE_H, 2000.0        # 20 N press shared by two columns, at knob height, PLA/PETG stiffness N/mm2
    w = L_OUT-IN; I = w*COL_D**3/12; print(f"20 N press: column gives {F*L**3/(3*E*I):.3f} mm, stress {F*L/(w*COL_D**2/6):.1f} N/mm2; glue area {(X1-X0)*BASE_D/100:.1f} cm2")
    k = w**3; Ip = c.P_H*c.PANEL_T**3/12; a = c.ex-c.PX0; b_ = c.PX1-c.ex; S = a+b_
    print(f"panel alone, simple beam between the side columns (window ignored, so at least): {20*a*a*b_*b_/(3*E*Ip*S):.1f} mm")
