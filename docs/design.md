# Reading the Paranal color-space audit

Each Paranal colormap assigns 256 sRGB colors to successive levels of a scalar field. All eight progress from dark to light, with Paranal Dusk running from deep plum to pale gold. Monotonic lightness helps the eye follow the ordering of the data. [Crameri, Shephard & Heron (2024)](https://doi.org/10.1002/cpz1.1126)

**Path and step size.** The audit converts the distributed sRGB colors to CAM02-UCS. In the 3D plot, height represents lightness (J′) and the two horizontal axes (a′ and b′) represent chromatic position. The Euclidean distance between neighboring entries is the perceptual step size, ΔE′. The step-error plot shows the percentage by which each of the 255 steps departs from the map's mean. A flat trace at zero means equal spacing in this model. [Viscm](https://github.com/matplotlib/viscm) · [Annotated diagnostic plots](https://bids.github.io/colormap/)

**Fine detail and accessibility.** Lightness span measures the contrast available across the whole map. The lightness curve shows how much of that contrast is available in the shadows, midtones and highlights. Small local changes in lightness can make fine spatial structure hard to see even if ΔE′ is constant. The numerical audit also checks grayscale lightness ordering for ordinary vision and under severity-100 protan, deutan and tritan simulations. Display quantization and viewing conditions affect the contrast that reaches a viewer. [Kovesi (2015)](https://arxiv.org/abs/1509.03700) · [Nuñez, Anderton & Renslow (2018)](https://doi.org/10.1371/journal.pone.0199239)

**Compare the same pixels.** In an astronomical image, much of the signal may occupy a narrow intensity interval. Use identical limits and normalization when comparing maps on one observation. With a nonlinear stretch, equal steps along a colormap correspond to equal increments in normalized intensity. A colorbar labeled in the physical units connects those colors back to the observation. [Duan et al. (2026)](https://arxiv.org/abs/2610.03720)

Run the [Jupyter tutorial](../examples/Paranal_Tutorial.ipynb) to see the color-space plots alongside the two observations. To run the numerical audit and save native Viscm figures for the checked-out tables, run these commands from the repository root.

```sh
python -m pip install -e '.[design]'
python scripts/audit_colormaps.py --viscm-dir build/viscm
```

To regenerate the individual DS9 files and their downloadable ZIP from the same tables, run `python scripts/export_ds9.py`.
