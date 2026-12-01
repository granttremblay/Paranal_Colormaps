"""Render the eight Paranal colormaps on one astronomical observation.

Run python examples/showcase.py or select another 2-D FITS image with --fits.
The default uses a local observation or, with Astropy, the bundled MeerKAT
cutout. If no observation is selected, it renders a Matplotlib terrain sample.
"""

import argparse
from importlib.util import find_spec
from pathlib import Path

import numpy as np
from matplotlib.cbook import get_sample_data
from matplotlib.figure import Figure

from paranal_colormaps import get_cmap, names
from paranal_colormaps.plot_style import RETINA_DPI, hero, style_context


ROOT = Path(__file__).resolve().parents[1]
MEERKAT = "MeerKAT_Galactic_Centre_1284MHz-StokesI.fits"
M82 = "m82_halpha.fits"


def read_fits(path):
    from astropy.io import fits

    with fits.open(path, memmap=False) as hdus:
        hdu = next((hdu for hdu in hdus if hdu.is_image and hdu.header.get("NAXIS") == 2), None)
        if hdu is None:
            raise ValueError(f"{path} contains no two-dimensional image HDU.")
        header = hdu.header
        height, width = hdu.shape
        x0, x1, y0, y1 = 0, width, 0, height
        title = header.get("OBJECT") or path.stem
        detail = header.get("TELESCOP", "") or path.name
        credit = path.name
        if header.get("SRCFILE") in (MEERKAT, M82) and "HISTORY" in header:
            credit = header["HISTORY"][0]  # Observation credit in the bundled cutouts.
        unit = header.get("BUNIT", "")
        if path.name == MEERKAT and (height, width) == (10527, 10121):
            x0, x1, y0, y1 = 2700, 6700, 4630, 7830
            title = "The Galactic Centre"
            detail = "MeerKAT   /   1.284 GHz   /   Stokes I"
            credit = "SARAO  ·  Heywood et al. (2022), The 1.28 GHz MeerKAT Galactic Center Mosaic, ApJ 925, 165  ·  doi:10.3847/1538-4357/ac449a"
            unit = "Jy/beam"
        elif path.name == M82 and (height, width) == (12288, 12288):
            # The rotated mosaic has zero-filled corners outside its footprint.
            # Keep the outflow and disk inside a fully observed 5.17′ × 4.13′ field.
            x0, x1, y0, y1 = 2820, 9020, 3470, 8430
            title = "Messier 82"
            detail = "Hubble Space Telescope   /   ACS F658N   /   Hα"
            credit = ("HST program 10776 (PI Matt Mountain)  ·  26,400 s  ·  "
                      "5.17′ × 4.13′  ·  North up, east left")
            unit = unit.lower()

        # Average native pixels into display pixels a few rows at a time. Limit
        # peak memory even for an 800 MB image, and exclude missing coverage.
        bin_size = max(1, int(np.ceil(max(x1 - x0, y1 - y0) / 850)))
        bin_size = min(bin_size, x1 - x0, y1 - y0)
        rows, cols = (y1 - y0) // bin_size, (x1 - x0) // bin_size
        image = np.full((rows, cols), np.nan, dtype=float)
        for start in range(0, rows, 8):
            end = min(start + 8, rows)
            section = hdu.section[y0 + start * bin_size:y0 + end * bin_size,
                                  x0:x0 + cols * bin_size]
            blocks = section.reshape(end - start, bin_size, cols, bin_size)
            finite = np.isfinite(blocks)
            counts = finite.sum(axis=(1, 3))
            summed = np.sum(blocks, axis=(1, 3), dtype=float, where=finite)
            np.divide(summed, counts, out=image[start:end], where=counts > 0)
    return image, title, detail, credit, unit


def load_observation(path):
    if path is None:
        data_dir = ROOT / "showoff_data"
        path = next((data_dir / name for name in (MEERKAT, M82) if (data_dir / name).is_file()), None)
        preview = ROOT / "examples" / "data" / "meerkat_preview.fits.gz"
        if path is None and preview.is_file() and find_spec("astropy") is not None:
            path = preview
    if path is not None:
        return read_fits(path)

    with np.load(get_sample_data("jacksboro_fault_dem.npz", asfileobj=False)) as sample:
        image = sample["elevation"][::-1]
    return image, "Jacksboro Fault", "Terrain elevation", "Elevation model  ·  Matplotlib sample data", "m"


def stretch_image(image):
    """Return the shared display intensities and limits in the image's native units."""
    valid = image[np.isfinite(image)]
    if not valid.size:
        raise ValueError("No finite pixels in the image.")
    low, high = np.percentile(valid, [2, 99.75])
    if low == high:
        low, high = valid.min(), valid.max()
    if low == high:
        raise ValueError("The image has constant intensity.")
    fraction = np.clip((image - low) / (high - low), 0, 1)
    display = np.arcsinh(64 * fraction) / np.arcsinh(64)
    return display, low, high


@style_context()
def make_gallery(image, title, detail, credit, unit):
    display, low, high = stretch_image(image)
    paper, ink, muted = "#f7f5f0", "#242027", "#655f67"
    fig = Figure(figsize=(13.4, 8.3), facecolor=paper)
    fig.text(.04, .948, "PARANAL COLORMAPS", color=muted, fontsize=10, weight="bold")
    hero(fig.text(.038, .874, title, fontsize=35, color=ink))
    fig.text(.96, .888, detail, ha="right", color=ink, fontsize=11)
    grid = fig.add_gridspec(2, 4, left=.04, right=.96, top=.795, bottom=.125,
                            wspace=.085, hspace=.27)
    ramp = np.linspace(0, 1, 256)[None, :]
    for slot, name in zip(grid, names):
        cmap = get_cmap(name)
        panel = slot.subgridspec(2, 1, height_ratios=[1, .052], hspace=.055)
        ax = fig.add_subplot(panel[0])
        ax.set_facecolor(paper)
        ax.imshow(display, origin="lower", interpolation="antialiased", cmap=cmap, vmin=0, vmax=1)
        ax.set_axis_off()
        ax.set_title(name.replace("_", " ").title(), loc="left", fontsize=13, pad=8, color=ink)
        strip = fig.add_subplot(panel[1])
        strip.imshow(ramp, aspect="auto", cmap=cmap, interpolation="nearest", vmin=0, vmax=1)
        strip.set_axis_off()
    if unit == "Jy/beam":
        low, high, unit = 1000 * low, 1000 * high, "mJy/beam"
    fig.text(.04, .066, f"Each ramp reads left to right from {low:.3g} to {high:.3g} {unit}."
             "   All panels share one asinh stretch.", color=ink, fontsize=10)
    fig.text(.04, .032, credit, color=muted, fontsize=8)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fits", type=Path, help="FITS file containing a 2-D image")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/images/paranal_showcase.png",
                        help="where to save the figure (default: %(default)s)")
    args = parser.parse_args()
    if args.fits is not None and not args.fits.is_file():
        parser.error(f"file not found: {args.fits}")
    try:
        observation = load_observation(args.fits)
        fig = make_gallery(*observation)
    except (ValueError, ImportError, OSError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=RETINA_DPI, facecolor=fig.get_facecolor())
    print(f"Saved {observation[1]} to {args.output}")


if __name__ == "__main__":
    main()
