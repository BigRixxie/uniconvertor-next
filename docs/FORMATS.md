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
| FIG | Verified | Verified | Text is verified for export only. The page size is `Custom`, as in the original: `fig2dev` makes SVG from such a file, but refuses PDF and PNG |
| CMX, CCX | Verified | Verified | Verified with files made by UniConvertor, not by CorelDRAW. No pictures. 32-bit CMX is refused with an error |
| CDR X5, X6 | Limited | - | Checked with one CorelDRAW file of each version, by comparison with the preview which CorelDRAW saves in the file. Rectangles, ellipses, curves, 24 bit pictures (checked in X6), plain fills and outlines. Skipped with a warning in the log: text, polygons, lenses and transparency, rounded corners. Gradient fills are lost |
| CDR 6 to X4 | Untested | Limited | No sample files. The importer of 6 to X3 is that of the original. Export writes CMX data, as the original does |
| CGM | Verified | Verified | Verified with files made by UniConvertor. No pictures |
| PLT | Verified | Verified | Contours only, the format has no fills |
| DST | Verified | Verified | Embroidery. Contours only |
| WMF | Verified | Not supported | 6 of 7 checked files of other applications look right, the seventh needs a font with Chinese characters. Text, bitmaps and saved state work, in the original they are lost |
| XAR | Limited | Not supported | 5 drawings of Xara Xtreme give the same picture as the original, except letter spacing. Conical, diamond, 3 and 4 color and fractal fills are lost, as in the original |
| PES | Verified | Not supported | Checked with 4 designs and 5 empty files, PES versions 1 to 7 |

## Bitmaps

| Format | Import | Export |
| --- | --- | --- |
| PNG | Verified | Verified |
| TIFF | Verified: bilevel, gray, palette, RGB, RGBA, CMYK, CMYK with alpha. Lab is refused | Not supported |
| JPEG, JPEG 2000, GIF, BMP, PCX, PPM, XBM, WEBP | Limited: a small picture is imported and its colors are checked | Not supported |
| XPM, PSD, XCF | Untested | Not supported |

An imported bitmap stays a bitmap inside of the vector document, it is not
traced.

## Palettes

SKP, GPL, Scribus, SOC, CPL, CorelDRAW XML, ASE and ACO are verified in both
directions. JCW is limited: it is tested by saving and loading, because the
original writes wrong colors to it.

## Not supported

CDR of CorelDRAW X7 and newer, encrypted CDR, 32-bit CMX, AI, EPS, EMF, PDF import, VSD, ODG.
UniConvertor prints an error for them.
