![Paranal, perceptually uniform colormaps for Matplotlib and DS9 by Grant Tremblay, over a twilight view of the observatory](docs/images/paranal_banner_web.webp)

# Paranal
## Perceptually Uniform Colormaps for Matplotlib and DS9, inspired by the skies over  Paranal Observatory

For my first postdoc, I was a [Fellow at the European Southern Observatory](https://www.eso.org) (ESO), spending half of my time at ESO's Paranal Observatory. My job was to operate Kueyen (❤️ miss you buddy), the second Unit Telescope of the [Very Large Telescope](https://www.eso.org/public/teles-instr/paranal-observatory/vlt/).

Each night, before our shift, we'd head out to the platform to watch [the most spectacular sunsets](https://www.granttremblay.com/blog/solitude) you could possibly imagine (I even saw three green flashes over the years). The sky would then fade through the most stunning shades of metallic purple and blue that I have never once been able to capture properly in a photograph (let alone a colormap 🥴).

Nevertheless, I think about these Paranal skies a lot. Out of boredom I've created a few perceptually uniform colormaps that at least *attempt* to take inspiration from some of these skies. They are designed to be used in Matplotlib and SAOImage DS9, and they are free for anyone to use.


<a href="docs/images/image_inspiration_dawn.png?raw=true"><img src="docs/images/thumbnails/dawn.webp" alt="Telescopes under a lilac dawn sky beside the Galactic Centre in pale blue" width="100%"></a>

<a href="docs/images/image_inspiration_sunset.png?raw=true"><img src="docs/images/thumbnails/sunset.webp" alt="The sun on the horizon beside the Galactic Centre in red and orange" width="100%"></a>

<a href="docs/images/image_inspiration_twilight.png?raw=true"><img src="docs/images/thumbnails/twilight.webp" alt="Mountain ridges beneath a fading twilight sky beside M82 in violet and gold" width="100%"></a>

<a href="docs/images/image_inspiration_midnight.png?raw=true"><img src="docs/images/thumbnails/midnight.webp" alt="A telescope laser against the Milky Way beside the Galactic Centre in moonlit blue" width="100%"></a>



[Browse the eight palettes](docs/images/palettes.png) · [Open the tutorial](examples/Paranal_Tutorial.ipynb) · [Download the DS9 lookup tables](docs/downloads/paranal-ds9-luts.zip?raw=true)

![The Galactic Centre in Paranal Dawn, Morning, Daylight, Noon, Dusk, Sunset, Twilight and Midnight](docs/images/paranal_showcase.png)

## How to use these in Python/Matplotlib

Clone this repository, ``cd`` and then run `python -m pip install .`. Pass the result of `get_cmap` to any Matplotlib function that accepts a colormap.

```python
import matplotlib.pyplot as plt
import numpy as np
from paranal_colormaps import get_cmap, names

y, x = np.ogrid[-1:1:160j, -1:1:160j]
intensity = np.exp(-6 * (x**2 + y**2))

fig, ax = plt.subplots(layout="constrained")
im = ax.imshow(intensity, cmap=get_cmap("paranal_sunset"), origin="lower")
fig.colorbar(im, ax=ax, label="Relative intensity")
ax.set(xlabel="Column (pixels)", ylabel="Row (pixels)")
plt.show()
```

`names` lists all eight colormap IDs. Append `_r` to reverse any map. For example, `paranal_dusk` goes from dark plum to pale gold as values increase, and `paranal_dusk_r` puts gold at the low end. To use a name directly, call `paranal_colormaps.register()` after importing the package, then pass `cmap="paranal_midnight"`.

## Use the maps in SAOImage DS9

[Download all eight DS9 lookup tables](docs/downloads/paranal-ds9-luts.zip?raw=true) or choose an [individual `.lut` file](src/paranal_colormaps/ds9/). No Python installation is needed. Unzip the download, open an image in DS9, and choose **Color → Colormap Parameters**. In that window choose **File → Open** and select a `.lut` file. Switch between loaded maps under **Color → User**, or choose **Color → Invert Colormap** to reverse one.

From the repository root, you can also load a map when opening an observation:

```sh
ds9 examples/data/m82_preview.fits.gz -cmap load src/paranal_colormaps/ds9/paranal_sunset.lut
```

Each file contains the same 256 RGB entries as its Matplotlib counterpart, in low-to-high data order. [DS9 color table formats](https://ds9.si.edu/doc/ref/file.html)

## Try it on the sky

The [Jupyter tutorial](examples/Paranal_Tutorial.ipynb) compares all eight maps on the MeerKAT 1.284 GHz Galactic Centre mosaic and on the Hubble ACS F658N image of M82 (program 10776). It also plots their paths in CAM02-UCS and shows how to read the lightness and color-step diagnostics. [MeerKAT observation: Heywood et al. (2022)](https://doi.org/10.3847/1538-4357/ac449a)

```sh
python -m pip install '.[tutorial]'
jupyter lab examples/Paranal_Tutorial.ipynb
```

The notebook runs offline with the small FITS cutouts in `examples/data/`. Every gallery is plotted from pixel values, so you can change the map or stretch. If you have the full observations, put `MeerKAT_Galactic_Centre_1284MHz-StokesI.fits` and `m82_halpha.fits` under `showoff_data/` at the repository root. The notebook uses each full file when available.

You can also render the M82 gallery directly from the bundled cutout.

```sh
python examples/showcase.py --fits examples/data/m82_preview.fits.gz --output build/m82.png
```

[View the M82 Hα gallery](docs/images/m82_showcase.png) · [View the 3D color-space audit](docs/images/visual_audit.png) · [Read the design notes](docs/design.md)

## Palette inspiration

Each panel pairs a photograph by Grant Tremblay with a DS9 view of the Galactic Centre or M82 in the corresponding colormap. Click a panel to open the full-resolution image.


## Match the gallery typography

Use `style_context()` around figure creation and saving for the same typography and 200 dpi PNGs. The notebook displays figures at 2× resolution. Titles use Proxima Nova Medium with its natural spacing, body text uses Regular, and panel headings use Bold. The theme uses locally installed fonts and falls back to DejaVu Sans. If you keep the Proxima Nova files in a separate folder, set `PARANAL_FONT_DIR` to its path before starting Python.

```python
from paranal_colormaps.plot_style import hero, style_context

with style_context():
    fig, ax = plt.subplots(layout="constrained")
    im = ax.imshow(intensity, cmap=get_cmap("paranal_dusk"), origin="lower")
    hero(ax.set_title("Paranal Dusk", fontsize=24))
    fig.colorbar(im, ax=ax, label="Relative intensity")
    fig.savefig("paranal_dusk.png")
```

## Repository layout

| Directory | Contents |
| --- | --- |
| [src/paranal_colormaps/](src/paranal_colormaps/) | Installable Python package, RGB tables, and individual DS9 lookup tables |
| [examples/](examples/) | Jupyter tutorial, plotting scripts, and small FITS cutouts |
| [docs/](docs/) | Design notes, gallery images, and the DS9 download |
| [scripts/](scripts/) | Tools for building the colormaps, auditing them, and exporting DS9 files |
