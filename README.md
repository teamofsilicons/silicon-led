# silicon-led

Last updated: 2026-12-26

The LED look behind the Team of Silicons images: the agents' wall, the mobile hero, and the orange. Give it a small
pixel image, where **one pixel is one LED** and black is unlit. It renders that image in Blender Cycles as a real LED
panel: each pixel becomes 2 × 2 round LEDs, with a diffuser glow at three sizes, a little variation from LED to LED,
a faint grid of unlit LEDs, and a glossy black front.

The renderer, `blender/build_wall.py`, is the same unchanged file that made the website's images. A panel rendered
here matches those images to within GPU rounding: at most 1–2 levels out of 255.

## How it works

This is a set of tools you run on your own computer. There is no server, account or network call.

1. You make a **panel**, a small PNG with one pixel per LED. Draw it by hand, or write a script with `ledart.py`.
2. `led check` reads the panel and reports what would look wrong. `led preview` draws a quick dot sketch with Pillow.
3. `led render` picks the size and exposure, then starts Blender in the background with `blender/build_wall.py`.
4. `build_wall.py` turns each pixel into 2 × 2 round LEDs with a glow, puts them on a glossy black wall, and renders it with Cycles. It uses the Mac's graphics chip when it can.

| Path | What it is |
| --- | --- |
| `led` | The command: `render`, `preview`, `check` and `pixelate`. |
| `ledart.py` | Helpers for drawing panels in code. |
| `blender/build_wall.py` | The renderer. Keep it unchanged, or new images stop matching the website's. |
| `examples/` | One script per finished artwork. |
| `test_led.py` | The automated tests. |
| `skills/led-style/SKILL.md` | The same workflow written for an agent. |

`BLENDER` is the only setting: the full path to Blender, if it isn't in the default place. Images are written next to the panel, or where `-o` says. Nothing else is stored.

GitHub runs the tests in `test_led.py` on every pull request and every push to `main`. To run them yourself, use
`python3 -m unittest -v` from the repository root, with Pillow installed. They draw every example and try `led check`,
`led preview` and `led pixelate`. They do not render, because that needs Blender, so also run `led check` on your panel
and look at a `--draft` render.

## Quick start

Use Python 3 with Pillow. Rendering also needs Blender with Cycles. On macOS the default is
`/Applications/Blender.app/Contents/MacOS/Blender`. Set `BLENDER` to the full path to your Blender executable
for any other installation.

From the repository root, draw the tropical landscape and check its colors and margins.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install Pillow
mkdir -p out
python3 examples/tropical.py out
./led check out/tropical-panel.png
./led preview out/tropical-panel.png
```

The dot preview is `out/tropical-panel-dots.png`. To render the 2880 × 1440 image, run

```sh
./led render out/tropical-panel.png --preset wide --exposure -2.10 -o out/tropical-lagoon-led-2880.png
```

To run `led` from another directory, add the repository to your path with `export PATH="$PWD:$PATH"`
while in the repository root. The [LED style guide](skills/led-style/SKILL.md) covers palette,
spacing, and exposure choices.

## Reproduce the artwork

The scripts generate their own panels from code. Use `out` as the last argument to keep generated files together.
Render the two landscapes one at a time.

```sh
python3 examples/alpine.py out
./led render out/alpine-panel.png --preset wide --exposure -1.95 -o out/alpine-lake-led-2880.png

python3 examples/codex.py out
./led render out/codex-panel.png --preset square --exposure -1.95 -o out/codex-led-1080.png
```

| Subject | Generator in `examples/` | Panel | Preset | Exposure |
| --- | --- | --- | --- | --- |
| Island Time | `tropical.py` | `tropical-panel.png` | wide | -2.10 |
| Afterglow | `alpine.py` | `alpine-panel.png` | wide | -1.95 |
| Codex | `codex.py` | `codex-panel.png` | square | -1.95 |
| Zap | `zap.py` | `zap-panel.png` | square | -1.9 |
| Golden-haired avatar | `boy.py` | `boy-panel.png` | square | -2.2 |
| GitHub mark | `github.py` | `github-panel.png` or `github-padded-panel.png` | square | -2.1 |
| Robot | `self_portrait.py` | `self-portrait-panel.png` | original aspect | auto |
| Orange | `orange.py` | `orange-panel.png` | square | auto |
| Agents | `agents.py mobile` or `agents.py wide` | `agents-mobile-panel.png` or `agents-wide-panel.png` | mobile or wide | auto |

### Animate Zap

The loop uses 24 poses at 12 frames per second. Keep the same exposure on every frame. Encoding requires FFmpeg.

```sh
python3 examples/zap_motion.py out
for panel in out/frames/zap-??-panel.png; do
  ./led render "$panel" --preset square --exposure -1.9 -o "${panel%-panel.png}-led.png" || break
done
ffmpeg -framerate 12 -i out/frames/zap-%02d-led.png -frames:v 24 -c:v libx264 -pix_fmt yuv420p -crf 14 -preset slow -movflags +faststart out/zap-motion-1080.mp4
ffmpeg -framerate 12 -i out/frames/zap-%02d-led.png -vf "scale=540:540:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=sierra2_4a" -loop 0 out/zap-motion-540.gif
```

## Command reference

```bash
led check thing-panel.png                     # catch what would go wrong, and see the exposure it picks
led preview thing-panel.png                   # a dot sketch in a second, for layout
led render thing-panel.png                    # the real render, at the panel's aspect, 1080 on the short side
led render thing-panel.png --preset mobile    # square 1080², wide 2880×1440, tablet 2048×1536, mobile 1080×1350
led render thing-panel.png --draft            # half size, 32 samples, for a fast look
led render thing-panel.png --angled           # the angled close-up with shallow focus, not straight on
led pixelate logo.png --width 48              # any image down to a panel, as a starting point to clean up by hand
```

`--exposure auto` is the default. It picks -1.0 for sparse sprites on black, as the agents use, and -1.8 for large
bright areas, as the orange uses, blending between the two. Pass a number to override it.

## Drawing a panel

Draw it by hand in any pixel editor, or in code with `ledart.py`:

```python
from ledart import Panel
p = Panel(56, 56)
p.sphere(28, 32, 18, ['#6E2406', '#A83A0A', '#DC5A0E', '#FF8418', '#FFA232', '#FFC060'],
         glint='#FFF4DC', rim='#FF4F7A')
p.sprite(ROWS, x, y, {'X': ['#FFD07A', '#E8435E'], 'E': '#FFFFFF'})   # a list is a gradient, light top-left
p.save('thing-panel.png', pad=5)
```

Two examples reproduce the website assets pixel for pixel.

- `examples/orange.py`: the orange with a leaf. It's about 36 LEDs across, shaded in bands, with a glint and a rim
  light.
- `examples/agents.py mobile|wide`: the five agents, laid out as the live mobile hero (s3e) or as the 18:9 wall.

## The rules that keep it looking right

- **One flat colour per LED, no antialiasing.** Give solid forms flat bands of 4–6 steps per colour. A gentle
  gradient across a sprite is fine, as on the agents. Soft edges and photo noise turn to mush.
- **Anything at or under 31/255 in its brightest channel is unlit.** Keep shadow colours above that, or make them
  black on purpose. `led check` counts the pixels that would vanish.
- **Keep highlights saturated.** The glow pushes pale colours to white, so the top band should be a rich colour.
  Use near-white only for small glints and eyes.
- **Leave a margin of 2 or more LEDs.** Otherwise the glow is cut off at the edge.
- **One accent light helps.** A thin rim of a contrasting colour on the shadow side makes a form look lit.
- **Density is the panel's size.** About 12 LEDs across reads as an icon, and 30–40 as an object. On a 1080px image,
  up to about 100 still shows separate dots.
- **No shared lines when placing several sprites.** For the free-floating look, give each a different height and
  avoid stacking them in columns. Near-misses of 1 LED look like mistakes, so offset by 2 or more.
