"""Rebuild the final sRGB tables from local design inputs.

The released tables are included in the package. Maintainers can pass a JSON
mapping of colormap IDs to records with a "stops" list of sRGB hex colors.
"""

import argparse
import json
from pathlib import Path

import numpy as np
from colorspacious import cspace_convert
from matplotlib.colors import to_hex, to_rgb
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "src" / "paranal_colormaps" / "tables.npz"

# These five ramps follow the initial trajectory between expanded endpoints.
ENDPOINTS = {
    "paranal_dawn": ("#19122f", "#fff0cf"),
    "paranal_morning": ("#102435", "#f7efe2"),
    "paranal_daylight": ("#121d41", "#e9f4fd"),
    "paranal_dusk": ("#fff4cf", "#291326"),
    "paranal_twilight": ("#13122b", "#fff0dc"),
}

# Noon moves from blue to amber through the middle of the intensity range.
NOON_STOPS = ("#102534", "#274772", "#46729c", "#7a929f",
              "#b89d80", "#e2b066", "#f5d798", "#fff0c7")


def arc_fraction(points):
    lengths = np.linalg.norm(np.diff(points, axis=0), axis=1)
    arc = np.r_[0.0, lengths.cumsum()]
    return arc / arc[-1]


def to_display_gamut(path):
    """Reduce chroma of out-of-gamut samples at fixed J′ and hue."""
    rgb = cspace_convert(path, "CAM02-UCS", "sRGB1")
    outside = ((rgb < -1e-10) | (rgb > 1 + 1e-10)).any(axis=1)
    if outside.any():
        targets = path[outside]
        trial = targets.copy()
        low = np.zeros(len(trial))
        high = np.ones(len(trial))
        for _ in range(25):
            mid = (low + high) / 2
            trial[:, 1:] = mid[:, None] * targets[:, 1:]
            rgb = cspace_convert(trial, "CAM02-UCS", "sRGB1")
            fits = ((rgb >= 0) & (rgb <= 1)).all(axis=1)
            low, high = np.where(fits, mid, low), np.where(fits, high, mid)
        path = path.copy()
        path[outside, 1:] *= low[:, None]
    return path


def initial_curve(name, source_hex):
    stops = [to_rgb(color) for color in source_hex]
    if name == "paranal_midnight":
        # Extend the navy ramp into moonlit blue. Lightness keeps increasing even
        # as chroma turns back toward neutral near the bright endpoint.
        stops.append(to_rgb("#d5e2f4"))
    jab = cspace_convert(stops, "sRGB1", "CAM02-UCS")
    chroma = jab[:, 1:]
    t = np.linspace(0, 1, 4097)
    if name == "paranal_midnight":
        j = np.linspace(jab[0, 0], jab[-1, 0], len(t))
        ab = CubicSpline(jab[:, 0], chroma, bc_type="natural")(j)
    else:
        knots = arc_fraction(chroma)
        ab = CubicSpline(knots, chroma, bc_type="natural")(t)
        s = arc_fraction(ab)
        j = PchipInterpolator(np.interp(knots, t, s), jab[:, 0])(s)
        if name == "paranal_morning":
            # Keep lightness increasing through the nearly white finish.
            linear_j = np.interp(s, [0, 1], jab[[0, -1], 0])
            j = 0.6 * j + 0.4 * linear_j
    path = to_display_gamut(np.column_stack((j, ab)))

    return sample_table(path)


def sample_table(path):
    """Sample a gamut-corrected CAM02-UCS path at equal arc lengths."""
    arc = arc_fraction(path)
    samples = np.linspace(0, 1, 256)
    table = np.column_stack([np.interp(samples, arc, col) for col in path.T])
    rgb = cspace_convert(table, "CAM02-UCS", "sRGB1")
    if rgb.min() < -1e-6 or rgb.max() > 1 + 1e-6:
        raise ValueError("Colormap left the sRGB gamut")
    return np.clip(rgb, 0, 1)


def build(name, source_hex):
    if name == "paranal_noon":
        knots = cspace_convert([to_rgb(color) for color in NOON_STOPS], "sRGB1", "CAM02-UCS")
    else:
        base = initial_curve(name, source_hex)
        if name not in ENDPOINTS:
            return base
        first, last = ENDPOINTS[name]
        ends = cspace_convert([to_rgb(first), to_rgb(last)], "sRGB1", "CAM02-UCS")
        # Trace the base ramp, including the last sample even when the stride
        # does not divide the table length, then attach the new endpoints.
        indices = np.r_[np.arange(0, len(base) - 1, 12), len(base) - 1]
        knots = cspace_convert(base[indices], "sRGB1", "CAM02-UCS")
        if to_hex(base[0]) != first:
            knots = np.vstack((ends[0], knots))
        if to_hex(base[-1]) != last:
            knots = np.vstack((knots, ends[-1]))

    decreasing = knots[0, 0] > knots[-1, 0]
    if decreasing:
        knots = knots[::-1]
    t = np.linspace(0, 1, 8193)
    j = np.linspace(knots[0, 0], knots[-1, 0], len(t))
    ab = PchipInterpolator(knots[:, 0], knots[:, 1:])(j)
    # Smooth across 2.5% of the lightness span and pin both endpoint colors.
    smooth = gaussian_filter1d(ab, sigma=.025 * (len(t) - 1), axis=0, mode="nearest")
    correction = (1 - t[:, None]) * (ab[0] - smooth[0]) + t[:, None] * (ab[-1] - smooth[-1])
    path = to_display_gamut(np.column_stack((j, smooth + correction)))
    # Sample in design order to retain the approved RGB entries exactly.
    # Dusk was designed light-to-dark; publish its samples dark-to-light.
    if decreasing:
        return sample_table(path[::-1])[::-1]
    return sample_table(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls", type=Path, help="local JSON file with the design control colors",
                        default=ROOT / "palette_inspiration" / "source_swatches.json")
    args = parser.parse_args()
    if not args.controls.is_file():
        parser.error("Supply local design inputs with --controls. The installed colormaps are ready to use.")
    controls = json.loads(args.controls.read_text())
    tables = {name: build(name, record["stops"]) for name, record in controls.items()}
    np.savez(TABLES, **tables)
    print(f"Wrote {len(tables)} tables to {TABLES}")
