"""Eight sequential Matplotlib colormaps inspired by the light at Paranal."""

from importlib.resources import files

import matplotlib as mpl
import numpy as np
from matplotlib.colors import ListedColormap

with files(__package__).joinpath("tables.npz").open("rb") as _stream, np.load(_stream) as _tables:
    _colors = {name: _tables[name] for name in _tables.files}
    names = tuple(_colors)


def get_cmap(name):
    """Return an independent colormap. Append '_r' for the reversed ramp."""
    forward = name.removesuffix("_r")
    if forward not in _colors:
        raise ValueError(f"Unknown colormap {name!r}. Choose from {', '.join(_colors)} or a reversed name.")
    colors = _colors[forward]
    return ListedColormap((colors if name == forward else colors[::-1]).copy(), name=name)


def register():
    """Register all forward and reversed names for use as cmap='paranal_dawn'."""
    for forward in _colors:
        for name in (forward, forward + "_r"):
            cmap = get_cmap(name)
            if name not in mpl.colormaps:
                mpl.colormaps.register(cmap)
            elif mpl.colormaps[name] != cmap:
                raise ValueError(f"The Matplotlib registry already contains a different {name!r}.")


__all__ = ["get_cmap", "names", "register"]
