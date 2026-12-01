"""Check the distributed tables with Viscm's perceptual metrics."""

import argparse
from pathlib import Path

import numpy as np
from colorspacious import cspace_convert

from paranal_colormaps import get_cmap, names

CVD_TYPES = ("protanomaly", "deuteranomaly", "tritanomaly")


def audit(name):
    cmap = get_cmap(name)
    rgb = cmap(np.arange(cmap.N))[:, :3]
    jab = cspace_convert(rgb, "sRGB1", "CAM02-UCS")
    steps = np.linalg.norm(np.diff(jab, axis=0), axis=1)
    worst = np.max(np.abs(steps / steps.mean() - 1))

    def ordered_lightness(colors):
        lightness = cspace_convert(colors, "sRGB1", "CIELab")[:, 0]
        return np.all(np.diff(lightness) > 0)

    simulations = []
    for cvd_type in CVD_TYPES:
        model = {"name": "sRGB1+CVD", "cvd_type": cvd_type, "severity": 100}
        simulations.append(np.clip(cspace_convert(rgb, model, "sRGB1"), 0, 1))

    # Measure display quantization separately from the floating-point LUT.
    distinct = len(np.unique(np.rint(255 * rgb).astype(int), axis=0))
    j_steps = np.diff(jab[:, 0])
    span = abs(jab[-1, 0] - jab[0, 0])
    chromatic_length = np.linalg.norm(np.diff(jab[:, 1:], axis=0), axis=1).sum()
    checks = {
        "sRGB gamut": np.isfinite(rgb).all() and rgb.min() >= 0 and rgb.max() <= 1,
        "uneven ΔE′": worst < .01,
        "J′ order": j_steps.min() > 0,
        "lightness span": span >= (60 if name == "paranal_sunset" else 75),
        "grayscale order": ordered_lightness(rgb),
    }
    for cvd_type, simulated in zip(CVD_TYPES, simulations):
        checks[f"{cvd_type} grayscale order"] = ordered_lightness(simulated)

    failures = [label for label, passed in checks.items() if not passed]
    status = "FAIL (" + ", ".join(failures) + ")" if failures else "ok"
    print(f"{name:25} {jab[0,0]:5.1f}→{jab[-1,0]:4.1f}  {span:5.1f}   {chromatic_length:5.1f}"
          f"   {100*worst:8.4f}%"
          f"   {j_steps.min():.3f}–{j_steps.max():.3f}"
          f"    {distinct:3}    {status}")
    return not failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", choices=names, help="audit one map (default: all eight)")
    parser.add_argument("--viscm-dir", type=Path, help="also save a Viscm diagnostic sheet for each selected map")
    args = parser.parse_args()
    selected = (args.map,) if args.map else names
    print("map                         J′ range     span   a′b′ path  max ΔE′ dev.     |ΔJ′|   8-bit")
    passed = [audit(name) for name in selected]
    if args.viscm_dir:
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib import pyplot as plt
        from viscm import viscm
        from paranal_colormaps.plot_style import RETINA_DPI, hero, style_context
        args.viscm_dir.mkdir(parents=True, exist_ok=True)
        with style_context():
            for name in selected:
                fig = plt.figure(figsize=(18, 10))
                display_name = name.replace("_", " ").title()
                viscm(get_cmap(name), figure=fig, name=display_name)
                hero(fig.suptitle(f"{display_name} in Viscm", fontsize=24))
                fig.savefig(args.viscm_dir / f"{name}.png", dpi=RETINA_DPI)
                plt.close(fig)
    return 0 if all(passed) else 1


if __name__ == "__main__":
    raise SystemExit(main())
