# Formats

What the words mean:

- **Verified**: tests compare the result with a file made by UniConvertor 2.0
  on Python 2.7 from the same source.
- **Limited**: works and is tested, but only as the note says.
- **Untested**: the code is ported and builds, but there was no sample file to
  check it with. Expect bugs.

Verified means the same as the original, not that every feature of the format
is supported.

## Vector graphics

| Format | Import | Export | Notes |
| --- | --- | --- | --- |
| SVG, SVGZ | Verified | Verified | Text is exported as curves. No filters, patterns or masks |
| SK2 | Verified | Verified | The native format, keeps text |
| SK1, SK | Verified | Verified | Pictures: export is verified, import is not compared, because the original hangs on its own files |
| PDF | Not supported | Verified | Text is exported as curves |
| FIG | Verified | Verified | Text is verified for export only |
| CMX, CCX | Verified | Verified | Verified with files made by UniConvertor, not by CorelDRAW. No pictures |
| CDR | Untested | Limited | Export writes CMX data, as the original does. CorelDRAW files were not available. In the original, import of CDR ignores ellipses, polygons, pictures and text |
| CGM | Verified | Verified | Verified with files made by UniConvertor. No pictures |
| PLT | Verified | Verified | Contours only, the format has no fills |
| DST | Verified | Verified | Embroidery. Contours only |
| WMF | Limited | Not supported | Verified with one hand made file: shapes and text |
| XAR | Untested | Not supported | |
| PES | Untested | Not supported | |

## Bitmaps

| Format | Import | Export |
| --- | --- | --- |
| PNG | Verified | Verified |
| TIFF | Verified: bilevel, gray, palette, RGB, RGBA, CMYK, CMYK with alpha | Not supported |
| JPEG, JPEG 2000, GIF, BMP, PCX, PPM, XBM, WEBP | Limited: a small picture is imported and its colors are checked | Not supported |
| XPM, PSD, XCF | Untested | Not supported |

An imported bitmap stays a bitmap inside of the vector document, it is not
traced.

## Palettes

SKP, GPL, Scribus, SOC, CPL, CorelDRAW XML, ASE and ACO are verified in both
directions. JCW is limited: it is tested by saving and loading, because the
original writes wrong colors to it.

## Not supported

CDR of CorelDRAW X4 and newer (ZIP based), AI, EPS, EMF, PDF import, VSD, ODG.
UniConvertor prints an error for them.
