# Ascii Flower Bouquet

A spinning 3D flower bouquet that runs right in your terminal. Daisies, tulips, a paper wrap with a ribbon, baby's breath, sparkles, and floating hearts. All drawn with text characters.

<p align="center">
  <img src="screenshot.png" alt="bouquet3d running in a terminal" width="600">
</p>

## Run it

You just need Python 3. No packages to install.

```bash
git clone https://github.com/YOUR_USERNAME/bouquet3d.git
cd bouquet3d
python3 bouquet3d.py
```

On Windows use `python bouquet3d.py` instead.

Put her name on it with `python bouquet3d.py Her Name`.

Click anywhere (or press space) to switch bouquet: sunflowers, lilies, roses in seven colours, and the original wildflower mix. Each one blooms open, has its own line typed underneath, and throws hearts from where you clicked. See them all and a heart draws itself around the bouquet.

Press `Ctrl+C` to stop it.

## Web version

`index.html` is the same bouquet for the browser, with an opening: a few typed lines, then a beating heart she taps to open. It is one file with no build step, so any static host works. Open it locally by double-clicking it.

The name defaults to the one set at the top of the script in `index.html`; `?name=Someone` in the link overrides it. The opening lines, flower lines and ending are in the same place.

## Tips

- Make your terminal window big, or zoom out a bit (`Ctrl -` / `Cmd -`). More space means a smoother looking bouquet.
- Use a terminal that supports 256 colors. Most do: macOS Terminal, iTerm2, Windows Terminal, VS Code, and pretty much anything on Linux.
- If the hearts show up as weird boxes, switch your terminal font to something with good Unicode support.

## Make it yours

Open `bouquet3d.py` and change the values at the top:

| Setting | What it does |
| --- | --- |
| `MESSAGE` | The text under the bouquet. Put their name in here. |
| `VARIANTS` | The bouquets and the line typed under each one. Write your own. |
| `FINALE` | The line that appears with the heart at the end |
| `SPIN_SPEED` | How fast it spins |
| `TILT` | How much you look down at it |
| `CAM_DIST` | Lower number = more dramatic perspective |
| `NUM_HEARTS` | How many hearts float in the background |
| `FPS` | Frame rate |

You can also swap the color lists (`PINK`, `RED`, `PURPLE`, etc.) to change the flowers. They're 256-color terminal codes.

## How it works

Every part of the bouquet is a set of 3D points. Each frame the points get rotated, projected onto the screen with perspective, and shaded based on a light direction. A depth buffer makes sure the closest thing wins each character spot. The flower heads are drawn as flat shapes that always face you so the petals stay readable while it spins.
