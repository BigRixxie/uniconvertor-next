# Changelog

## 2.1.0.dev0 (not released)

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

### Security

- SK, SK1, SK2 and SKP files and SVG transformations are parsed. The original
  executed them as Python code, so a document could run any command.
- Truncated FIG files do not cause an endless loop.
- Wrong sizes inside of CMX, CCX and CDR files do not allocate gigabytes.

### Fixed (bugs of the original)

- SVG: gradients in `objectBoundingBox` mode, which is the default one.
- SVG: `stroke-dasharray` separated with spaces, sizes in percent.
- FIG: conversion of files with text to SVG.
- SKP: conversion to other palette formats.
- CPL: spot colors. JCW: conversion of colors, names with padding.
- An empty file is reported as unsupported.
- Several conversions can be started at once on a new system.
- Gray pictures are recognized with new versions of ImageMagick.

### Removed

- `pdxf` and `cdrz` modules, which could not be imported in the original.
