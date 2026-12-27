# Changelog

## 2.1.0a2 (not released)

### Fixed

- Windows: a conversion could fail if several were started at once on the very
  first use of the program.

## 2.1.0a1

The first version of UniConvertor Next, an independent Python 3 port of
UniConvertor 2.0rc5.

### Changed

- Python 3.12 or newer is required, Python 2 is not supported.
- C extensions use the modern Python C API (capsules, buffers) and work with
  current Pillow, pycairo, ReportLab, Little CMS 2 and ImageMagick 6 or 7.
- The package is built with `pyproject.toml`. Python 2 build scripts are removed.
- Bulk conversion returns exit code 1 if any file fails. It was always 0.
- An incomplete output file is removed when a conversion fails.
- Skipped SVG objects are reported with `--verbose`.
- 32-bit CMX is refused with an error. The original wrote an empty picture.

### Added

- Windows installer and portable archive, packages for Ubuntu 24.04, 26.04 and
  Debian 13.
- CDR import: ZIP based files of CorelDRAW X5 and X6 (X4 is accepted, but not
  tested), ellipses, pictures (X4 and newer), styles of objects.
- WMF import: bitmaps of `DibStretchBlt` and `DibBitBlt` records.

### Security

- SK, SK1, SK2 and SKP files and SVG transformations are parsed. The original
  executed them as Python code, so a document could run any command.
- Truncated FIG and CDR files do not cause an endless loop.
- Wrong sizes inside of CMX, CCX, CDR and XAR files do not allocate gigabytes.

### Fixed (bugs of the original)

- SVG: gradients in `objectBoundingBox` mode, which is the default one.
- SVG: `stroke-dasharray` separated with spaces, sizes in percent.
- WMF: `TextOut` text was lost, `ExtTextOut` text could be read from a wrong
  place, saved state was never restored, colors of palette bitmaps shifted,
  files without a placeable header were stretched to A4.
- XAR: conversion of gradients to SVG, gradients with RGB and CMYK colors to
  PDF.
- Text of regular weight was drawn with a condensed or extra light face, if the
  font has no face named Regular, for example with all DejaVu fonts installed.
- FIG: conversion of files with text to SVG.
- SKP: conversion to other palette formats.
- CPL: spot colors. JCW: conversion of colors, names with padding.
- An empty file is reported as unsupported.
- Several conversions can be started at once on a new system.
- Gray pictures are recognized with new versions of ImageMagick.

### Removed

- `pdxf` and `cdrz` modules, which could not be imported in the original. Files
  which `cdrz` was meant for are opened by `cdr`.
