# Roadmap

What is done and verified is listed in [docs/FORMATS.md](docs/FORMATS.md).

## Before the first release

1. Check CDR import with real CorelDRAW files, versions 7 to X3. Freely
   licensed samples are needed.
2. The same for XAR, WMF and PES.
3. Tests of XPM, PSD and XCF import.
4. Run CI on GitHub for the first time and fix what it finds.

## Later

- CDR of CorelDRAW X4 and newer. The files are ZIP archives; the original has
  an unfinished module for them (see the history of `src/uc2/formats/cdrz`).
- CDR import: ellipses, polygons, pictures and text. The original ignores them.
- SVG export: gradients of skewed objects lose the skew, because only end
  points are saved. `gradientTransform` should be written.
- SVG import: patterns, masks, inherited gradient attributes, sizes in percent
  for circle radius.
- Binary wheels for Linux with bundled libraries (`auditwheel`).
- Windows and macOS: builds of the C extensions, CI, installers.
- Optional graphical interface with drag and drop and batch conversion, after
  the engine is stable.
