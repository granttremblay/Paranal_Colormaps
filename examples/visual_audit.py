"""Draw the CAM02-UCS paths and diagnostics of the packaged Matplotlib ramps.

python examples/visual_audit.py
python examples/visual_audit.py --map paranal_midnight --show
"""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
from colorspacious import cspace_convert
from mpl_toolkits.mplot3d.art3d import Line3DCollection

from paranal_colormaps import get_cmap, names
from paranal_colormaps.plot_style import RETINA_DPI, hero, style_context

ROOT = Path(__file__).resolve().parents[1]
PAPER = "#f8f7f4"
INK = "#252733"
MUTED = "#555966"
GRID = "#d4d4d3"
ACCENT = "#414a79"


def color_samples(name):
    cmap = get_cmap(name)
    rgb = cmap(np.arange(cmap.N))[:, :3]
    return rgb, cspace_convert(rgb, "sRGB1", "CAM02-UCS")


def draw_path(ax, rgb, jab, compact=False):
    """Use identical limits and physical scale for all three coordinates."""
    xyz = jab[:, [1, 2, 0]]  # horizontal chromatic coordinates, vertical lightness
    segments = np.stack((xyz[:-1], xyz[1:]), axis=1)
    # A narrow outline keeps nearly white swatches legible on the light panels.
    width = 4 if compact else 8
    ax.add_collection3d(Line3DCollection(segments, colors="#62636c", linewidths=width + 1,
                                         capstyle="round"))
    ax.add_collection3d(Line3DCollection(segments, colors=(rgb[:-1] + rgb[1:]) / 2,
                                         linewidths=width, capstyle="round"))
    for i, marker in ((0, "o"), (-1, "D")):
        ax.scatter(*xyz[i], c=rgb[[i]], marker=marker, s=34 if compact else 86,
                   edgecolors=INK, linewidths=.8, depthshade=False)

    ax.set(xlim=(-40, 40), ylim=(-40, 40), zlim=(0, 100),
           xticks=[-30, 0, 30], yticks=[-30, 0, 30], zticks=[0, 50, 100])
    ax.set_box_aspect((80, 80, 100))
    ax.set_proj_type("ortho")
    ax.view_init(elev=19, azim=-59)
    ax.set_facecolor(PAPER)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("#eeeeec")
        axis.pane.set_edgecolor(GRID)
        axis.line.set_color(GRID)
    ax.tick_params(labelsize=7 if compact else 10, pad=-3 if compact else 1, colors=MUTED)
    pad = -8 if compact else 3
    ax.set_xlabel("a′", labelpad=pad)
    ax.set_ylabel("b′", labelpad=pad)
    ax.set_zlabel("J′", labelpad=pad)


def ramp(ax, rgb):
    ax.imshow(rgb[None, :, :], aspect="auto", interpolation="nearest", extent=(0, 1, 0, 1))
    ax.set_axis_off()


def heading(fig, title, subtitle, **subtitle_style):
    hero(fig.text(.055, .952, title, fontsize=27, va="top", color=INK))
    fig.text(.056, .875, subtitle, fontsize=10.5, va="top", color=MUTED, **subtitle_style)


@style_context()
def overview(plt):
    fig = plt.figure(figsize=(14.2, 8.9), facecolor=PAPER)
    heading(fig, "Paranal in color space",
            "Height shows lightness (J′). The a′ and b′ axes show chromatic position. "
            "Circles mark the low data value and diamonds mark the high value.")
    nrows = (len(names) + 3) // 4
    grid = fig.add_gridspec(nrows, 4, left=.056, right=.965, bottom=.062, top=.795,
                            hspace=.23, wspace=.15)
    for cell, name in zip(grid, names):
        rgb, jab = color_samples(name)
        panel = cell.subgridspec(5, 1, height_ratios=(.10, .70, .07, .04, .09), hspace=0)
        title = fig.add_subplot(panel[0])
        title.set_axis_off()
        title.text(0, .55, name.replace("_", " ").title(), fontsize=15, weight="bold",
                   va="center", color=INK)
        draw_path(fig.add_subplot(panel[1], projection="3d"), rgb, jab, compact=True)
        ramp(fig.add_subplot(panel[3]), rgb)
        stats = fig.add_subplot(panel[4])
        stats.set_axis_off()
        steps = np.linalg.norm(np.diff(jab, axis=0), axis=1)
        stats.text(0, .10, f"J′  {jab[0,0]:.1f} → {jab[-1,0]:.1f}", fontsize=9, color=MUTED)
        stats.text(1, .10, f"mean ΔE′  {steps.mean():.3f}", fontsize=9, color=MUTED, ha="right")

    fig.text(.056, .019, "All panels share the same axes. ΔE′ is the distance between "
             "successive lookup-table colors in CAM02-UCS.", fontsize=9, color=MUTED)
    return fig


@style_context()
def detail(plt, name):
    rgb, jab = color_samples(name)
    x = np.linspace(0, 1, len(rgb))
    steps = np.linalg.norm(np.diff(jab, axis=0), axis=1)
    deviation = 100 * (steps / steps.mean() - 1)
    direction = np.sign(jab[-1, 0] - jab[0, 0])
    reversals = np.count_nonzero(direction * np.diff(jab[:, 0]) < 0)

    fig = plt.figure(figsize=(12.6, 7.5), facecolor=PAPER)
    heading(fig, name.replace("_", " ").title(),
            f"{name}   /   CAM02-UCS   /   {len(rgb)} lookup-table colors", family="monospace")
    grid = fig.add_gridspec(2, 2, left=.063, right=.95, bottom=.155, top=.735,
                            width_ratios=(1.2, 1), wspace=.24, hspace=.65)
    ax = fig.add_subplot(grid[:, 0], projection="3d")
    draw_path(ax, rgb, jab)
    ax.set_title("Path through color space", fontsize=16, color=INK, pad=7)
    ramp(fig.add_axes((.083, .091, .38, .02)), rgb)
    fig.text(.083, .059, "0   Circle", fontsize=9, color=MUTED)
    fig.text(.463, .059, "Diamond   1", fontsize=9, color=MUTED, ha="right")

    light = fig.add_subplot(grid[0, 1])
    err = fig.add_subplot(grid[1, 1])
    for ax in (light, err):
        ax.set_facecolor(PAPER)
        ax.set_xlim(0, 1)
        ax.set_xticks([0, .25, .5, .75, 1])
        ax.tick_params(colors=MUTED, labelsize=9, length=3)
        ax.spines[["top", "right"]].set_visible(False)
        for spine in ("left", "bottom"):
            ax.spines[spine].set_color(GRID)
        ax.grid(axis="y", color=GRID, alpha=.75, linewidth=.65)
        ax.set_axisbelow(True)
    light.set_title("Perceptual lightness", loc="left", fontsize=15, color=INK)
    light.set_ylim(0, 100)
    light.set_ylabel("J′")
    light.plot(x, jab[:, 0], color=ACCENT, linewidth=2)
    light.text(1, 1.025, f"{reversals} reversals", ha="right", transform=light.transAxes,
               fontsize=9, color=MUTED)
    err.set_title("Adjacent color steps", loc="left", fontsize=15, color=INK)
    err.plot((x[1:] + x[:-1]) / 2, deviation, color=ACCENT, linewidth=1.25)
    err.axhline(0, linewidth=.75, linestyle="--", color=MUTED, zorder=0)
    bound = max(.01, 1.15 * np.max(np.abs(deviation)))
    err.set_ylim(-bound, bound)
    err.set_ylabel("ΔE′ from mean (%)")
    err.set_xlabel("Normalized data value")
    fig.text(.566, .060, f"Mean step  {steps.mean():.4f} ΔE′      "
             f"Max. deviation  {np.max(np.abs(deviation)):.4f}%", fontsize=10, color=MUTED)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--map", choices=names,
                        help="show one map with its lightness and step-size traces")
    parser.add_argument("--output", type=Path, help="figure path (default: docs/images/visual_audit*.png)")
    parser.add_argument("--show", action="store_true", help="open the figure for interactive rotation")
    args = parser.parse_args()
    if not args.show:
        matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    with plt.rc_context({"grid.color": GRID, "grid.linewidth": .65, "axes.labelcolor": INK}):
        fig = detail(plt, args.map) if args.map else overview(plt)
        suffix = "_" + args.map.removeprefix("paranal_") if args.map else ""
        output = args.output or ROOT / "docs/images" / f"visual_audit{suffix}.png"
        output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output, dpi=RETINA_DPI)
        print(f"Saved {output}")
        if args.show:
            plt.show()
        plt.close(fig)


if __name__ == "__main__":
    main()
