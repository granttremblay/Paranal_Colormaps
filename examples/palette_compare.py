"""Render the eight Paranal colormaps at full resolution."""

import argparse
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure

from paranal_colormaps import get_cmap, names
from paranal_colormaps.plot_style import RETINA_DPI, hero, style_context


ROOT = Path(__file__).resolve().parents[1]


@style_context()
def make_plate():
    figure = Figure(figsize=(11, 1.45 + 0.70 * len(names)), facecolor="#F9F9F7")
    ax = figure.add_axes((0.045, 0.035, 0.91, 0.94))
    ax.set_xlim(0, 1)
    ax.set_ylim(len(names) + 1.50, 0)
    ax.set_axis_off()
    ink, secondary = "#191C2A", "#555B6B"
    hero(ax.text(0, 0.42, "The Paranal colormaps", fontsize=27, color=ink, va="center"))

    for x, label, align in [(0, "MATPLOTLIB NAME", "left"), (.31, "LOW", "left"), (1, "HIGH", "right")]:
        ax.text(x, 1.22, label, fontsize=8, ha=align,
                weight="bold", color=secondary, va="center")

    gradient = np.linspace(0, 1, 256)[None, :]
    for index, name in enumerate(names):
        top = 1.45 + index
        ax.axhline(top, color="#D3D4D7", linewidth=0.65)
        ax.text(0, top + 0.36, name.replace("_", " ").title(), fontsize=14, weight="bold",
                color=ink, va="center")
        ax.text(0, top + 0.69, name, family="monospace", fontsize=8,
                color=secondary, va="center")
        ax.imshow(gradient, cmap=get_cmap(name), extent=(.31, 1, top + .76, top + .24),
                  interpolation="nearest", aspect="auto")
    return figure


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "docs/images/palettes.png")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    make_plate().savefig(args.output, dpi=RETINA_DPI)
