# Music streamer case

A 3D-printed case and wiring plan for a small music streamer that runs [squeezelite-esp32](https://github.com/sle118/squeezelite-esp32), with a screen and knob on the front and optical, coax and USB ports on the back.

![The finished streamer playing music](images/photo_finished.jpg)

> **Status:** built and playing music, as the photos show. Printers and boards differ a little, so print the small test piece first.

**Inside, before the hood goes on:** the ESP32 board on the left, the audio board on the right, and the screen and encoder on the front panel.

![Inside the streamer, with the screen on](images/photo_inside.jpg)

**The design:**

![Case preview](images/case_preview.png)

## Parts

| Part | Details |
|---|---|
| ESP32 board | YD-ESP32-23 (ESP32-S3 N16R8), 64 × 28 mm, mounted upside down so the pins point up |
| Audio board | GLA "I2S to COAX/OPT" with WM8805 chip, 50 × 50 mm |
| Screen | 3.12" OLED, SSD1322, 256 × 64, 16 pins, 100.5 × 33.5 mm board |
| Knob | EC11 rotary encoder module, 24.2 × 27 mm board, 6.7 mm thread |

## Print files

Closed case: **153.7 × 80 × 43.6 mm**

| File | What it is | How to print |
|---|---|---|
| [`case_platform.stl`](stl/case_platform.stl) | Bottom and back panel; holds all the boards | Flat, as it opens. PETG is best, because the ESP32 clips bend |
| [`case_front_panel.stl`](stl/case_front_panel.stl) | Front panel for the screen and knob | Face down |
| [`case_hood.stl`](stl/case_hood.stl) | Top and both sides in one piece | Top on the bed, as it opens |
| [`front_support.stl`](stl/front_support.stl) | Glue-in support behind the front panel, so it does not bend when you press the knob | Standing up, as it opens |
| `knob_….stl` | Knob for the encoder, in four versions: [choose yours](#knob) | Top face on the bed, as it opens |
| [`test_ports_and_clips.stl`](stl/test_ports_and_clips.stl) | Small test print of the ESP32 clips and port openings | Flat, as it opens |

The USB opening in the back panel has a 27 mm bridge. If you add supports there, keep them away from the ESP32 clips.

## Screws

| Where | Screw | Number |
|---|---|---|
| Screen to front panel | M2.5 × 5 mm, pan head (not longer) | 4 |
| GLA board to its posts | M3 × 6 mm, pan head | 3 |
| Hood, from below | M3 × 10 mm, button head | 4 |
| Optical connector to back panel | 3 × 8 mm self-tapping | 1 |

They all go straight into the plastic. The ESP32 clicks in, and the encoder uses its own nut.

## Assembly

1. **Front panel:** screw on the screen **upside down**, with its pins on the left seen from the front. Then add the encoder, with its pins at the top.
2. **GLA board:** put its connectors through the back panel, then fix it to the posts and to the back panel.
3. **ESP32:** photograph the pin labels first. With the pins up, slide the USB end into its opening and press the other end down until it clicks.
4. **Wiring:** slide the front panel into its grooves and connect the wires.
5. **Hood:** lower it straight down and screw it on from below.

### Glue in the front support

Two columns stand right behind the front panel, one on each side of the encoder.

![Front support](images/front_support.png)

1. Take the front panel out. Put the support on the bottom plate with its columns at the front, and the right end of its foot against the right column of the plate.
2. Slide the panel back in with the screen and encoder on it. The metal box of the encoder drops between the two columns. Push the support forward until both columns touch the panel, and mark its place.
3. Take the panel out, roughen both surfaces and glue the foot to the bottom plate with superglue or epoxy.
4. Put the panel back before the glue is dry and check that both columns touch it.

Glue only the foot, not the panel, so that you can still take the panel out.

## Knob

22 mm wide, as high as the screen window, with a recess that hides the nut.

![Knob](images/knob.png)

With the encoder mounted, measure from the front of the panel to the tip of the shaft. All versions are for a 6 mm thick shaft:

| Shaft | About 17.5 mm sticks out | About 12.5 mm sticks out |
|---|---|---|
| D-shape (one flat side) | [`knob_D_long.stl`](stl/knob_D_long.stl) | [`knob_D_short.stl`](stl/knob_D_short.stl) |
| Round with fine teeth | [`knob_toothed_long.stl`](stl/knob_toothed_long.stl) | [`knob_toothed_short.stl`](stl/knob_toothed_short.stl) |

Push it on until the shaft reaches the end of the hole. That leaves 1.5 mm between the knob and the panel for pressing. For another length or a tighter fit, change the numbers at the top of `source/knob.py`.

## Wiring

**[Wiring sheet (PDF, one A4 page)](wiring/wiring_sheet.pdf)**

![Wiring sheet](wiring/wiring_sheet.png)

Settings for squeezelite-esp32 (NVS editor on its web page):

```
dac_config      model=I2S,bck=42,ws=2,do=41,mck=1
spi_config      data=11,clk=12,dc=9
display_config  SPI,width=256,height=64,cs=10,reset=13,HFlip,VFlip,driver=SSD1322
rotary_config   A=4,B=5,SW=6,volume,longpress
```

- Use a **32-bit build**. The GLA board may expect 24-bit sound, and a 16-bit build is then too short for it.
- The start-up command must contain `-o I2S`.
- The 5V pin of the ESP32 board gives USB power only if its two IN-OUT pads are joined with solder. Measure first.
- Compare the labels printed on your own boards with the sheet before you connect anything.

## Change the design

The case is made by Python scripts in [`source`](source). They need Python 3 with `numpy` and `matplotlib`. Run them inside that folder:

| Script | Makes |
|---|---|
| `streamer_case.py` | The three case files, and checks that nothing collides. The sizes are at the top |
| `test_piece.py` | The test print, and compares it with the platform |
| `front_support.py` | The glue-in support, and checks that it fits |
| `knob.py` | The four knobs |
| `render_preview.py` | The preview picture |
| `wiring_sheet.py` | The wiring sheet |
| `gla_check_sheet.py` | The [measurement sheet](docs/gla_check_sheet.pdf) for the GLA board |
| `case_fit_tests.py` | Board sizes and the code that writes STL files, used by the other scripts |

## Licence

[MIT](LICENSE): you may use, change, share and sell this design, as long as you keep the copyright notice.
