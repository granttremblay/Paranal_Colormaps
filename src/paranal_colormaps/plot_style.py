"""Typography and output resolution for the Paranal example figures."""

import os
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.ft2font import FT2Font


RETINA_DPI = 200
_FAMILY = "Proxima Nova"


@lru_cache(maxsize=1)
def _sans_families():
    # Matplotlib discovers installed fonts, but Adobe Fonts on macOS also
    # activates desktop faces from a private folder with numeric filenames.
    folders = []
    if os.environ.get("PARANAL_FONT_DIR"):
        folders.append(Path(os.environ["PARANAL_FONT_DIR"]).expanduser())
    folders.append(Path.home() / "Library/Application Support/Adobe/CoreSync/plugins/livetype/.r")
    manager = font_manager.fontManager
    registered = {Path(entry.fname) for entry in manager.ttflist}
    for folder in folders:
        if not folder.is_dir():
            continue
        for path in folder.iterdir():
            if path.suffix.lower() not in {".otf", ".ttf"} or path in registered:
                continue
            try:
                face = FT2Font(str(path))
                # Some Adobe "Bold It" faces report an upright style to
                # Matplotlib. Register just the three upright faces we use.
                if face.family_name == _FAMILY and face.style_name in {"Regular", "Medium", "Bold"}:
                    manager.addfont(str(path))
                    registered.add(path)
            except (OSError, RuntimeError):
                continue
    if any(entry.name == _FAMILY for entry in manager.ttflist):
        return [_FAMILY, "DejaVu Sans"]
    return ["DejaVu Sans"]


@contextmanager
def style_context():
    """Use the gallery fonts and 2× PNG export settings within a with block."""
    with mpl.rc_context({
        "font.family": _sans_families(),
        "font.weight": "normal",
        "axes.titleweight": "bold",
        "font.monospace": ["DejaVu Sans Mono"],
        "figure.dpi": RETINA_DPI / 2,
        "savefig.dpi": RETINA_DPI,
    }):
        yield


def hero(text_artist):
    """Use the Medium face for a heading with its natural spacing."""
    text_artist.set_fontfamily(_sans_families())
    text_artist.set_fontweight("medium")
    return text_artist
