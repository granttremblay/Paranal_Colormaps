![Paranal, perceptually uniform colormaps for Matplotlib and DS9 by Grant Tremblay, over a twilight view of the observatory](docs/images/paranal_banner_web.webp)

# Paranal
## Perceptually Uniform Colormaps for Matplotlib and DS9, inspired by the skies over  Paranal Observatory



[Browse the palettes](docs/images/palettes.png) · [Open the tutorial](examples/Paranal_Tutorial.ipynb) · [Download the DS9 lookup tables](docs/downloads/paranal-ds9-luts.zip?raw=true)

For my first postdoc, I was a [Fellow at the European Southern Observatory](https://www.eso.org) (ESO), spending half of my time at ESO's Paranal Observatory. My job was to operate Kueyen (❤️ miss you buddy), the second Unit Telescope of the [Very Large Telescope](https://www.eso.org/public/teles-instr/paranal-observatory/vlt/).

Each night, before our shift, we'd head out to the platform to watch [the most spectacular sunsets](https://www.granttremblay.com/blog/solitude) you could possibly imagine (I even saw three green flashes over the years). The sky would then fade through the most stunning shades of metallic purple and blue that I have never once been able to capture properly in a photograph (let alone a colormap 🥴).

Nevertheless, I think about these Paranal skies a lot. Out of boredom I've created a few perceptually uniform colormaps that at least *attempt* to take inspiration from some of these skies. They are designed to be used in Matplotlib and SAOImage DS9, and they are free for anyone to use.


<a href="docs/images/image_inspiration_dawn.png?raw=true"><img src="docs/images/thumbnails/dawn.webp" alt="Telescopes under a lilac dawn sky beside the Galactic Centre in pale blue" width="100%"></a>

<a href="docs/images/image_inspiration_sunset.png?raw=true"><img src="docs/images/thumbnails/sunset.webp" alt="The sun on the horizon beside the Galactic Centre in red and orange" width="100%"></a>

<a href="docs/images/image_inspiration_twilight.png?raw=true"><img src="docs/images/thumbnails/twilight.webp" alt="Mountain ridges beneath a fading twilight sky beside M82 in violet and gold" width="100%"></a>

<a href="docs/images/image_inspiration_midnight.png?raw=true"><img src="docs/images/thumbnails/midnight.webp" alt="A telescope laser against the Milky Way beside the Galactic Centre in moonlit blue" width="100%"></a>

Here are all eight colormaps you can choose: 

![The Galactic Centre in Paranal Dawn, Morning, Daylight, Noon, Dusk, Sunset, Twilight and Midnight](docs/images/paranal_showcase.png)

## How to use these in Python/Matplotlib

Clone this repository, ``cd`` into it, and then run `python -m pip install .`. Within Python, you can pass the result of `get_cmap` to any Matplotlib function that accepts a colormap. For example: 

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

## How to use the colormaps in SAOImage DS9

[Download all eight DS9 lookup tables](docs/downloads/paranal-ds9-luts.zip?raw=true) or choose an [individual `.lut` file](src/paranal_colormaps/ds9/). Unzip the download, open an image in DS9, and choose **Color → Colormap Parameters**. In that window choose **File → Open** and select a `.lut` file. Switch between loaded maps under **Color → User**, or choose **Color → Invert Colormap** to reverse one.

From the repository root, you can also load a map when opening an observation:

```sh
ds9 examples/data/m82_preview.fits.gz -cmap load src/paranal_colormaps/ds9/paranal_sunset.lut
```

[A note on DS9 color table formats](https://ds9.si.edu/doc/ref/file.html)

## Example notebook

I include a Claude-generated [Jupyter tutorial](examples/Paranal_Tutorial.ipynb) that walks you through some use cases in Python. To install its dependencies and run it, do this: 

```sh
python -m pip install '.[tutorial]'
jupyter lab examples/Paranal_Tutorial.ipynb
```

## A caution, how these were made, a note on perceptual uniformity

The caution is that these aren't actually that great for data display (lol), and you'd probably be better off going with e.g. `viridis`. Especially for low contrast faint features, 
you'll find several better defaults whose perceptual lightness changes more evenly with normalized intensity. But hey, this was just a dumb quick side project, so who cares. To be fair to me, these *are* very perceptually uniform maps and work well in most situations. 

Each colormap contains 256 colors spaced along a path in **CAM02-UCS**, a color space in which distance approximates perceived color difference. The aim is for one step along the normalized data scale to produce a similarly visible change in color, whether that step falls in the shadows, midtones, or highlights. [Luo, Cui & Li (2006)](https://doi.org/10.1002/col.20227)

Using Claude (sorry but I aint got time for anything else), the color tables were audited for uniformity by measuring the distance (ΔE′) between every pair of neighboring colors. Across all eight maps, the largest departure from a map’s own mean step size is **0.0325%**, in Paranal Noon. Perceptual lightness (J′) also increases at every one of the 255 steps in each forward map, so higher values consistently appear lighter. [Kovesi (2015)](https://arxiv.org/abs/1509.03700). 

[![Paths of all eight Paranal colormaps in CAM02-UCS. Height represents lightness, circles mark low data values, and diamonds mark high values.](docs/images/visual_audit.png)](docs/images/visual_audit.png?raw=true)

[Inspect Paranal Midnight’s lightness and step-size curves](docs/images/visual_audit_midnight.png?raw=true). In the lower-right panel, zero means that a color step exactly matches the map’s mean step size.

### Credits

Coding done (initially, a few years ago) by Grant Tremblay, then Claude Opus 5.5, a bit of GPT Astra 6.2 after I ran out of Claude credits for the day. Photos and design are by Grant. You are free to use these however you wish, without attribution. I am happy to take pull requests, but I'm not really going to spend anymore time on this largely irrelevant nostalgia trip!


-- ❤️Grant

<a href="docs/images/grant_at_paranal.jpg?raw=true"><img src="docs/images/grant_at_paranal.jpg" alt="blah" width="50%"></a>
(my buddy Linda and I at sunset) 

<a href="docs/images/grant_at_paranal_2.jpg?raw=true"><img src="docs/images/grant_at_paranal_2.jpg" alt="blah" width="50%"></a>
(pic of the time I brought my mom & dad to Chile) 
