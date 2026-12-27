# UniConvertor Next

A universal vector graphics converter for Python 3.

> **This is an independent fork.** UniConvertor Next is a Python 3 port of
> [UniConvertor 2.0](https://github.com/sk1-project/uniconvertor) by Ihor E.
> Novikov and the sK1 Project. It is not made, endorsed or supported by the
> sK1 Project. Please report problems of this port
> [here](https://github.com/BigRixxie/uniconvertor-next/issues), not to the
> original authors.

![Demo: SVG to PDF, WMF to SVG and PES to SVG](docs/images/demo.gif)

*Real commands and results, drawn by librsvg and Poppler.*

**Status: alpha, a command line program.** There is no graphical interface yet.
Results are compared with files made by the original application, see
[docs/FORMATS.md](docs/FORMATS.md).

## Download and install

Files are on the [Releases](https://github.com/BigRixxie/uniconvertor-next/releases)
page. If it is empty, nothing is published yet:
[build from source](#build-from-source).

### Windows, 64 bit

1. Download `uniconvertor-next-…-windows-x64-setup.exe` and run it. Python and
   administrator rights are not needed.
2. Open **UniConvertor Next** in the Start menu, or a new terminal, and type:

```bat
uniconvertor drawing.svg drawing.pdf
```

The installer is not signed, so Windows can show "Windows protected your PC".
Compare the [checksum](#checksums) first, then choose *More info*, *Run anyway*.
Uninstall it in *Settings, Apps*.

Without installation: unpack `…-windows-x64-portable.zip` and run `prompt.cmd`.

### Ubuntu 24.04, Ubuntu 26.04, Debian 13 (amd64)

Download the `.deb` file for your system, then in its directory:

```sh
sudo apt install ./uniconvertor-next-*.deb
uniconvertor drawing.svg drawing.pdf
```

Uninstall: `sudo apt remove uniconvertor-next`. Each file works only on the
system in its name.

### Checksums

Download `SHA256SUMS` too. Linux:

```sh
sha256sum -c --ignore-missing SHA256SUMS
```

Windows (PowerShell), compare the result with the line in `SHA256SUMS`:

```powershell
Get-FileHash .\uniconvertor-next-*-setup.exe
```

## Formats

| | Read | Write |
| --- | --- | --- |
| Drawings | SVG, SVGZ, SK2, SK1, SK, FIG, CMX, CCX, CGM, PLT, DST, WMF, PES; partly XAR and CDR X5, X6 | SVG, SVGZ, PDF, SK2, SK1, SK, FIG, CMX, CGM, PLT, DST |
| Pictures | PNG, TIFF, JPEG, JPEG 2000, GIF, BMP, PCX, PPM, XBM, WEBP | PNG |
| Palettes | SKP, GPL, Scribus, SOC, CPL, CorelDRAW XML, ASE, ACO, JCW | the same |

Not supported: reading of PDF, AI, EPS, EMF, and CDR of CorelDRAW X7 or newer.
CDR 6 to X4, XPM, PSD and XCF are not tested with real files. What is lost in
every format is written in [docs/FORMATS.md](docs/FORMATS.md).

Vector objects stay vector objects: Bezier curves, colors, gradients and
transparency are converted, not rasterized.

## More examples

```sh
uniconvertor drawing.svg drawing.fig
uniconvertor --format=PDF "clipart/*.svg" clipart_pdf/
```

All options are described in [docs/CLI.md](docs/CLI.md).

## Platforms

| System | State |
| --- | --- |
| Ubuntu 24.04, 26.04, Debian 13, amd64 | Package is installed, tested and removed in clean containers |
| Windows, 64 bit | Installer is tested on a clean Windows Server 2025 of GitHub, the portable version also on one Windows 11 computer. Windows 10 is not tested. Outlines of letters can differ from Linux by about a point |
| Other Linux, ARM | Not tested, build from source |
| macOS | Not tested, no package |

## Build from source

### Linux

You need Python 3.12 or newer, a C compiler and four libraries.

Debian 12, Ubuntu 24.04 and newer:

```sh
sudo apt install build-essential pkg-config python3-dev python3-venv \
    libcairo2-dev libpango1.0-dev liblcms2-dev libmagickwand-dev
```

Fedora (package names are not tested):

```sh
sudo dnf install gcc pkgconf python3-devel cairo-devel pango-devel \
    lcms2-devel ImageMagick-devel
```

Then:

```sh
git clone -b python3-port https://github.com/BigRixxie/uniconvertor-next
cd uniconvertor-next
python3 -m venv .venv
.venv/bin/pip install .
.venv/bin/uniconvertor --parts
```

Debian 12 has Python 3.11, so a newer Python is needed there.

### Windows

Tests pass with Python of [MSYS2](https://www.msys2.org), not with Python from
python.org. In the "UCRT64" terminal of MSYS2:

```sh
P=mingw-w64-ucrt-x86_64
pacman -S git $P-gcc $P-pkgconf $P-cairo $P-pango $P-lcms2 $P-imagemagick \
    $P-python $P-python-pip $P-python-build $P-python-setuptools \
    $P-python-cairo $P-python-pillow $P-python-reportlab
git clone -b python3-port https://github.com/BigRixxie/uniconvertor-next
cd uniconvertor-next
python -m build --wheel --no-isolation
python -m pip install --break-system-packages --no-deps dist/*.whl
uniconvertor --parts
```

How the packages are made: [packaging](packaging) and
[package.yml](.github/workflows/package.yml).

## Python API

The package is still called `uc2`, as in the original:

```python
import uc2
from uc2.formats import get_loader, get_saver

app = uc2.uc2_init()
app.init_mngrs()  # color management

doc = get_loader('drawing.svg')(app.appdata, 'drawing.svg')
get_saver('drawing.pdf')(doc, 'drawing.pdf')
doc.close()
```

## Differences from UniConvertor 2.0

- Documents cannot run code. The original executed the content of SK, SK1,
  SK2 and SKP files and SVG transformations as Python code.
- Bugs of the original are fixed where a conversion lost data, for example SVG
  gradients in the default `objectBoundingBox` mode were painted with one color.
- CDR files of CorelDRAW X5 and X6 can be opened, with the limits listed in
  [docs/FORMATS.md](docs/FORMATS.md).
- `cdrz` and `pdxf` modules are removed. They could not be imported in the
  original either.

The full list is in [CHANGELOG.md](CHANGELOG.md).

## License

GNU Affero General Public License, version 3 or later, see [LICENSE](LICENSE).

Copyright (C) Ihor E. Novikov, Maxim S. Barabash and contributors of the sK1
Project. The years are in the headers of the source files.
Changes of the Python 3 port: contributors of UniConvertor Next.

UniConvertor Next uses these libraries, which are not a part of this
repository:

| Library | License |
| --- | --- |
| [cairo](https://cairographics.org), [pycairo](https://github.com/pygobject/pycairo) | LGPL-2.1 or MPL-1.1 |
| [Pango](https://pango.org), [GLib](https://gitlab.gnome.org/GNOME/glib) | LGPL-2.1 or later |
| [Little CMS 2](https://www.littlecms.com) | MIT |
| [ImageMagick](https://imagemagick.org) | ImageMagick License |
| [Pillow](https://python-pillow.org) | MIT-CMU |
| [ReportLab](https://www.reportlab.com) | BSD |
