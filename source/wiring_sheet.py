# Music streamer - wiring sheet. A4 portrait, all page units in mm. The drawing and the tables come from the same lists.
import re
from itertools import combinations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle

# ---------- data ----------
# pin rows as mounted (upside down, pins up), seen from above, listed from FRONT (antenna) to BACK (USB)
ROWS = {"left": "3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V GND".split(),
        "right": "GND TX(43) RX(44) 1 2 42 41 40 39 38 37 36 35 0 45 48 47 21 20 19 GND GND".split()}
FORBIDDEN = {35, 36, 37, 19, 20, 0, 3, 45, 46, 48}
# (pin, name, target, text in table). target: int = GPIO, (row, position from front) = power or ground pin, None = no wire
GLA = [("1", "GND", ("right", 21), "GND, right row, back"), ("2", "VDD (5-12 V)", ("left", 20), "5V, left row (note 3)"),
       ("3", "MCLK", 1, ""), ("4", "LRCK", 2, ""), ("5", "BCLK", 42, ""), ("6", "SDATA", 41, "")]
SCREEN = [("1", "GND", ("left", 21), "GND, left row, back"), ("2", "VDD", ("left", 0), "3V3, left row, front"),
          ("3", "NC", None, "nothing"), ("4", "SCLK (D0)", 12, ""), ("5", "SDIN (D1)", 11, ""), ("6", "D2", None, "nothing")]
SCREEN += [(str(n), t, ("left", 21), "GND") for n, t in zip(range(7, 14), "D3 D4 D5 D6 D7 RD WR".split())]
SCREEN += [("14", "D/C", 9, ""), ("15", "RST", 13, ""), ("16", "CS", 10, "")]
KNOB = [("", "GND (or C)", ("right", 0), "GND, right row, front"), ("", "+ / VCC", ("left", 1), "3V3, second (never 5V)"),
        ("", "CLK (A, S1)", 4, ""), ("", "DT (B, S2)", 5, ""), ("", "SW (KEY)", 6, "")]
DEVICES = {"GLA": GLA, "Screen": SCREEN, "Knob": KNOB}
SETTINGS = {"dac_config": "model=I2S,bck=42,ws=2,do=41,mck=1",
            "spi_config": "data=11,clk=12,dc=9",
            "display_config": "SPI,width=256,height=64,cs=10,reset=13,HFlip,VFlip,driver=SSD1322",
            "rotary_config": "A=4,B=5,SW=6,volume,longpress"}
# which setting must hold the GPIO of which wire
LINK = {("GLA", "MCLK"): ("dac_config", "mck"), ("GLA", "LRCK"): ("dac_config", "ws"),
        ("GLA", "BCLK"): ("dac_config", "bck"), ("GLA", "SDATA"): ("dac_config", "do"),
        ("Screen", "SCLK (D0)"): ("spi_config", "clk"), ("Screen", "SDIN (D1)"): ("spi_config", "data"),
        ("Screen", "D/C"): ("spi_config", "dc"), ("Screen", "RST"): ("display_config", "reset"),
        ("Screen", "CS"): ("display_config", "cs"), ("Knob", "CLK (A, S1)"): ("rotary_config", "A"),
        ("Knob", "DT (B, S2)"): ("rotary_config", "B"), ("Knob", "SW (KEY)"): ("rotary_config", "SW")}
NOTES = [
 "Connect with USB unplugged.",
 "Check the labels printed on your own boards before you connect. Go by the label, not the position.",
 "5V pin: on this board it gives USB power only if the two IN-OUT pads are joined with solder. Measure first: plug in USB and check for "
 "5 V between 5V and GND. After joining, never connect another 5 V supply to that pin while USB is plugged in.",
 "Screen: resistors R19 and R21 fitted, R18 and R20 empty (4-wire SPI).",
 "HFlip and VFlip turn the picture 180 degrees, because the screen is mounted upside down. If the picture is upside down, remove both.",
 "Knob turns the wrong way? Swap A and B in rotary_config.",
 "Do not use 35, 36, 37 (memory), 19, 20 (USB), 0, 3, 45, 46 (start-up), 48 (LED). Knob: not 39 (firmware refuses it).",
 "No sound, or only noise? The start-up command must contain -o I2S. If it does, try a 32-bit build of squeezelite-esp32: the GLA board "
 "may expect 24-bit sound, and a 16-bit build is then too short for it."]

# ---------- self-check of the data ----------
gpio_pos = {}
for side, names in ROWS.items():
    assert len(names) == 22
    for i, n in enumerate(names):
        m = re.fullmatch(r"(?:TX\(|RX\()?(\d+)\)?", n)
        if m:
            assert int(m[1]) not in gpio_pos, f"GPIO {m[1]} is in the rows twice"
            gpio_pos[int(m[1])] = (side, i)
parsed = {k: {a: int(b) for a, b in re.findall(r"(\w+)=(\d+)(?=,|$)", s)} for k, s in SETTINGS.items()}
wired = {(d, name): t for d, rows in DEVICES.items() for _, name, t, _ in rows if isinstance(t, int)}
assert len(set(wired.values())) == len(wired), "a GPIO is used twice"
for key, g in wired.items():
    assert g in gpio_pos, f"{key}: GPIO {g} is not on the board"
    assert g not in FORBIDDEN, f"{key}: GPIO {g} is forbidden"
    s, p = LINK[key]
    assert parsed[s][p] == g, f"{key}: wire {g}, setting {s} {p}={parsed[s][p]}"
in_settings = [v for k, d in parsed.items() for p, v in d.items() if p not in ("width", "height")]
assert sorted(in_settings) == sorted(wired.values()), "settings and wires hold different GPIOs"
for d, rows in DEVICES.items():                                  # power and ground wires must land on the right kind of pin
    for _, name, t, txt in rows:
        if isinstance(t, tuple): assert ROWS[t[0]][t[1]] == re.match(r"\w+", txt)[0], (d, name)
used = {}                                                        # board pin -> (device, screen/plug pin, name)
for d, rows in DEVICES.items():
    for pin, name, t, _ in rows:
        pos = gpio_pos[t] if isinstance(t, int) else t
        if pos is None: continue
        assert pos not in used or used[pos][0] == d == "Screen", f"two devices on {pos}"
        used.setdefault(pos, (d, pin, name))
print(f"wire check OK: {len(wired)} GPIO wires, each used once, on the board, allowed, and equal to the settings")

# ---------- page ----------
plt.rcParams["font.family"] = "DejaVu Sans"
MM = 1/25.4
fig = plt.figure(figsize=(210*MM, 297*MM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 210); ax.set_ylim(0, 297); ax.axis("off")
GREY, RED, DARK, PCB = "#555555", "#c1121f", "#30343a", "#eef3ef"
COL = {"GLA": "#1d5fa8", "Screen": "#1b7a43", "Knob": "#a34a00"}
rend = fig.canvas.get_renderer()
def text(x, y, s, size=8, **k):
    k.setdefault("va", "center"); return ax.text(x, y, s, fontsize=size, **k)
def width(s, size):
    t = text(0, 0, s, size); w = t.get_window_extent(rend).width / fig.dpi / MM; t.remove(); return w
def chip(x, y, w, s, fc, h=4.1):
    ax.add_patch(FancyBboxPatch((x+.6, y-h/2+.6), w-1.2, h-1.2, boxstyle="round,pad=0.6", fc=fc, ec="black", lw=.5))
    text(x+w/2, y-.1, s, 7.8, color="white", weight="bold", ha="center")

text(12, 287, "Music streamer  -  wiring sheet", 14, weight="bold", va="baseline")
text(12, 281, "Each coloured label shows where the wire goes. Tick the box when the wire is done.", 8, color=GREY, va="baseline")

# ---------- 1. ESP32 as mounted ----------
S, CW = 2.0, 25.5                                                # drawing scale, chip width
BX, BW = 12+CW+3, 28*S; BY, P = 143, 2.54*S; BH = 21*P+3*S       # board left, width, bottom edge, pin pitch, height
text(12, 272, "1. ESP32 from above, as it sits in the case", 10, weight="bold", va="baseline")
cx = BX+BW/2
text(cx, BY+BH+7.5, "BACK of the case (USB)", 8.5, weight="bold", ha="center")
for dx in (-6.5, 6.5): ax.add_patch(Rectangle((cx+(dx-4.5)*S, BY+BH-4), 9*S, 7, fc="#cfd3d8", ec="black", lw=.7))
for dx in (-6.5, 6.5): text(cx+dx*S, BY+BH+1.4, "USB", 7.5, ha="center")
ax.add_patch(Rectangle((cx-9*S, BY-6*S), 18*S, 7*S, fc="#dddddd", ec="black", lw=.7))
text(cx, BY-3*S, "antenna", 8, ha="center")
ax.add_patch(Rectangle((BX, BY), BW, BH, fc=PCB, ec="black", lw=1.1, zorder=2))
text(cx, BY-6*S-4, "FRONT of the case (screen, knob)", 8.5, weight="bold", ha="center")
text(cx, BY+BH/2+6, "YD-ESP32-23", 8.5, weight="bold", ha="center", zorder=4)
text(cx, BY+BH/2-3, "upside down,\npins up", 8, ha="center", zorder=4, linespacing=1.4)
for side, names in ROWS.items():
    L = side == "left"; sg = 1 if L else -1
    px = cx - sg*12.7*S                                          # the two rows are 25.4 mm apart
    for i, n in enumerate(names):
        y = BY+1.5*S+i*P; u = used.get((side, i)); num = re.search(r"\d+", n)
        bad = n not in ("3V3", "5V") and num and int(num[0]) in FORBIDDEN
        if u:
            d, pin, name = u
            c = RED if n in ("3V3", "5V") else DARK if n == "GND" else COL[d]
            x0 = 12 if L else BX+BW+3
            ax.plot([px, x0+CW if L else x0], [y, y], color=c, lw=1.8, zorder=3)
            chip(x0, y, CW, "Screen 1, 7-13" if (d, pin) == ("Screen", "1") else " ".join(filter(None, [d, pin, name.split(" (")[0].replace("+ / ", "")])), c)
            ax.add_patch(Circle((px, y), 1.45, fc=c, ec="black", lw=.6, zorder=4))
        else:
            ax.add_patch(Circle((px, y), 1.2, fc="white", ec="#888888", lw=.6, zorder=4))
            if bad: ax.plot(px, y, "x", color="black", ms=4, mew=1, zorder=5)
        text(px+sg*2.6, y, ("GPIO " if u and n.isdigit() else "")+n, 8, ha="left" if L else "right", zorder=4,
             weight="bold" if u else "normal", color="black" if u else GREY)

# legend
ly = 119
for x, w, s, c in ((12, 13, "GLA", COL["GLA"]), (27, 16, "Screen", COL["Screen"]), (45, 14, "Knob", COL["Knob"]),
                   (61, 27, "power 3V3, 5V", RED), (90, 17, "ground", DARK)): chip(x, ly, w, s, c)
ax.add_patch(Circle((14, ly-6.5), 1.2, fc="white", ec="#888888", lw=.6)); text(17, ly-6.5, "no wire", 8)
ax.add_patch(Circle((36, ly-6.5), 1.2, fc="white", ec="#888888", lw=.6)); ax.plot(36, ly-6.5, "x", color="black", ms=4, mew=1)
text(39, ly-6.5, "do not use (note 7)", 8)
text(12, ly-12.5, "Screen RST goes to GPIO 13, not to the ESP32 pin named RST.", 8)

# ---------- 2, 3, 4. tables ----------
TX, TR, RH = 130, 198, 4.95
y = 272
def table(y, no, d, title, rows):
    text(TX, y, f"{no}. {title}", 10, weight="bold", va="baseline", color=COL[d]); y -= 4.6
    haspin = any(r[0] for r in rows); nx = TX+(13 if haspin else 6)
    if haspin: text(TX+6, y, "Pin", 7.5, color=GREY)
    text(nx, y, "Name", 7.5, color=GREY); text(TX+35, y, "ESP32", 7.5, color=GREY)
    y -= RH*.5+.6
    for k, (pin, name, t, txt) in enumerate(rows):
        yc = y-RH/2
        ax.plot([TX, TR], [y, y], color="#bbbbbb", lw=.5)
        if t is not None: ax.add_patch(Rectangle((TX+.4, yc-1.55), 3.1, 3.1, fc="white", ec="black", lw=.8))
        if pin: text(TX+6, yc, pin, 8, weight="bold")
        text(nx, yc, name, 8, color=GREY if t is None else "black")
        if isinstance(t, int):
            text(TX+35, yc, f"GPIO {t}", 8, weight="bold", color=COL[d]); text(TX+51, yc, f"{gpio_pos[t][0]} row", 7.5, color=GREY)
        else:
            text(TX+35, yc, txt, 7.6 if t else 8, weight="bold" if t and txt == "GND" else "normal",
                 color=GREY if t is None else RED if txt[0] in "35" else "black")
        y -= RH
    ax.plot([TX, TR], [y, y], color="#bbbbbb", lw=.5)
    return y
y = table(y, 2, "GLA", "GLA board, plug CN3", GLA)-7.5
ys = y-4.6-RH*.5-.6
y = table(y, 3, "Screen", "Screen SSD1322", SCREEN)-7.5
bt, bb = ys-6*RH-.8, ys-13*RH+.8                                 # bracket beside screen pins 7-13
ax.plot([TX+44, TX+45.5, TX+45.5, TX+44], [bt, bt, bb, bb], color="black", lw=.9)
text(TX+47.5, (bt+bb)/2, "join at the\nscreen, then\nto GND", 7.6, linespacing=1.4,
     bbox=dict(fc="white", ec="none", pad=1.5))
y = table(y, 4, "Knob", "Knob EC11", KNOB)

# ---------- 5, 6. settings and notes ----------
y = 92
text(12, y, "5. Settings: type these in squeezelite-esp32 (web page, NVS editor)", 10, weight="bold", va="baseline")
ax.add_patch(Rectangle((12, y-24), 186, 21.5, fc="#f4f4f4", ec="#999999", lw=.6))
for i, (k, v) in enumerate(SETTINGS.items()):
    yy = y-5.6-i*5.05
    text(15, yy, k, 9, family="DejaVu Sans Mono", weight="bold"); text(48, yy, v, 9, family="DejaVu Sans Mono")
y = 62
text(12, y, "6. Notes", 10, weight="bold", va="baseline"); y -= 5
for i, n in enumerate(NOTES, 1):
    lines = [""]
    for w in n.split():
        t = (lines[-1]+" "+w).strip()
        if width(t, 8) > 180: lines.append(w)
        else: lines[-1] = t
    text(12, y, f"{i}.", 8, weight="bold")
    for l in lines: text(17, y, l, 8); y -= 4.1
    y -= .9

# ---------- self-check of the page: no text over other text, none cut off, none too small ----------
fig.canvas.draw()
items = [(t.get_text(), t.get_window_extent(rend), t.get_fontsize()) for t in ax.texts if t.get_text().strip()]
for s, b, f in items:
    assert f >= 7.5, f"too small: {s}"
    assert b.x0 > 0 and b.y0 > 0 and b.x1 / fig.dpi / MM <= 200 and b.y1 / fig.dpi / MM < 297, f"cut off: {s}"
for (s1, a, _), (s2, b, _) in combinations(items, 2):
    dx, dy = min(a.x1, b.x1)-max(a.x0, b.x0), min(a.y1, b.y1)-max(a.y0, b.y0)
    assert dx <= 0 or dy <= 1, f"overlap: {s1!r} / {s2!r}"
print(f"page check OK: {len(items)} texts, no overlap, none cut off, smallest {min(f for *_, f in items)} pt, last note ends at {y:.0f} mm")
fig.savefig("wiring_sheet.pdf"); fig.savefig("wiring_sheet.png", dpi=170)
