---
name: led-style
description: Make images in the Team of Silicons LED style, where pixel art glows as round LEDs on a black panel, as on teamofsilicons.com's agent wall and hero. Use when asked for an asset, icon, illustration, hero or wall "in the LED style", "like the agents", "like the orange", or any glowing pixel or LED-panel image, including turning a logo or drawing into one.
---

# LED style

The look comes from one renderer, which is the `led` command in the silicon-led checkout. Its input is a
small PNG where **one pixel is one LED** and black is unlit. Its output is a Blender Cycles render of a real LED panel.
That's the same unchanged renderer that made the website's images, so stay with it: never imitate the glow in
CSS, in PIL, or with a filter.

Read the repository’s `README.md` once per session for the commands and the rules. This file is the workflow.

## Workflow

1. **Say what you'll make, in words, first.** Name the subject, its density (how many LEDs across), the palette, and the
   output size or preset. Let the user correct it before you draw.
2. **Draw the panel in code** with `ledart.py` (`Panel.sphere`, `Panel.sprite`, `put`, `noise`, `mix`, `grad`).
   Write the script and its panels in a folder of their own for the asset: the user's project if they named one,
   otherwise `out/<name>/`. Start from the closest example:
   - `examples/orange.py`: a dense object lit like a ball in bands, with a leaf drawn from geometry.
   - `examples/agents.py`: sprites from rows of letters, with a diagonal gradient per sprite, placed on a layout.
   - `examples/alpine.py` and `examples/tropical.py` draw layered landscapes on 200 × 100 panels.
   - `examples/zap_motion.py` shows how to vary poses while keeping a consistent exposure.

   For a logo or a drawing the user gives you, start with `led pixelate IMAGE --width N`, then clean the result up
   by hand in code.
3. **`led check PANEL`** must say "looks right". Fix anything it flags: pixels too dark to light, washed-out
   near-whites, or art without margin.
4. **`led preview PANEL`, then look at the dot sketch yourself** before any render. Iterate here, because it
   takes seconds. When a composition is uncertain, put 2–4 options side by side in one sheet and let the user pick
   before you render anything.
5. **`led render PANEL [--preset …]`**, run in the foreground with a 600000 ms timeout. Run renders **one at a time,
   never in parallel**. Use `--draft` for a fast look. Look at the result yourself:
   - If bright areas wash to white, lower the exposure (`--exposure -1.8` to `-2.4`) and saturate the top band.
   - If it looks dim and flat, raise the exposure toward -1.0.
6. **Share the final image**, plus a short line on what changed. Save each version under a new name, and
   never overwrite one the user has seen, so they can compare.

## Things learned making the real assets

- **Shade solid forms in 4–6 flat bands.** Add a little `noise` texture to move cells between bands (peel, stone).
  Add a few near-white glint LEDs, and a thin rim of a contrasting colour on the shadow side. That rim is what makes
  the orange look lit.
- **Keep the top band rich** (#FFC060, not #FFE0B0). The glow turns pale colours white. Yellows and golds wash out
  first: on the autumn leaves, a gold top band of #FFE36A went cream and #FFCC30 held. Pale veins should be only about
  25% toward white.
- **Auto exposure only counts how much is lit, not how bright it is.** Bright, warm palettes need about -2.0 even
  when auto picks around -1.5, so check the first render and lower the exposure if it looks creamy.
- **Placing several sprites** (heroes, walls):
  - For a free-floating "zero gravity" look, avoid shared baselines, mirrored pairs, grids and columns.
  - Space the gaps unevenly but keep the whole balanced, with no empty or heavy corner and no sprite stranded at an edge.
  - A 1-LED near-miss in alignment looks like a mistake, so offset by 2 or more or align exactly.
  - The lowest sprite sets a hero's bottom edge, so choose it deliberately.
  - Keep the group's footprint near square for a phone hero.
- **When a site crops to the art**, report the glow extent of the render at luminance > 60, and say which sprite sets
  each edge, because nudges can change which one does:

  ```python
  import numpy as np; from PIL import Image
  a = np.asarray(Image.open(path).convert('L')).astype(int); ys, xs = np.where(a > 60)
  print(xs.min(), xs.max(), ys.min(), ys.max())
  ```
- **Density:** about 12 LEDs across reads as an icon, and 30–40 as an object. On a 1080px image, up to about 100
  still shows separate dots.
