# Roadmap

What is done and verified is listed in [docs/FORMATS.md](docs/FORMATS.md).

## Before the final 2.1.0

1. Check CDR import with real CorelDRAW files, versions 6 to X4. Freely
   licensed samples are needed.
2. Tests of XPM, PSD and XCF import.
3. The first CI run on macOS.

## Later

- CDR of CorelDRAW X7 and newer. No sample files yet.
- CDR import: text, polygons, gradients, lenses, rounded corners.
- CMX import: 32-bit files (version 2).
- XAR import: conical, diamond, 3 and 4 color and fractal fills.
- SVG export: gradients of skewed objects lose the skew, because only end
  points are saved. `gradientTransform` should be written.
- SVG import: patterns, masks, inherited gradient attributes, sizes in percent
  for circle radius.
- Signed Windows installer.
- Binary wheels for Linux with bundled libraries (`auditwheel`).
- Python from python.org on Windows: only Python of MSYS2 is tested.
- Optional graphical interface with drag and drop and batch conversion, after
  the engine is stable.
