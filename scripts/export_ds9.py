"""Rebuild the DS9 lookup tables and their downloadable ZIP from the master maps."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "paranal_colormaps"
LUT_DIR = PACKAGE / "ds9"
BUNDLE = ROOT / "docs" / "downloads" / "paranal-ds9-luts.zip"


def main():
    LUT_DIR.mkdir(parents=True, exist_ok=True)
    BUNDLE.parent.mkdir(parents=True, exist_ok=True)
    with np.load(PACKAGE / "tables.npz") as tables, ZipFile(BUNDLE, "w") as bundle:
        for name in tables.files:
            lut = LUT_DIR / f"{name}.lut"
            with lut.open("w", encoding="ascii", newline="\n") as stream:
                np.savetxt(stream, tables[name], fmt="%.17g")
            # A fixed timestamp keeps repeated exports byte-for-byte identical.
            entry = ZipInfo(lut.name)
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, lut.read_bytes(), compress_type=ZIP_DEFLATED)
        print(f"Wrote {len(tables.files)} lookup tables to {LUT_DIR} and {BUNDLE}")


if __name__ == "__main__":
    main()
