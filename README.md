# UniConvertor Next

A universal vector graphics converter for Python 3.

> **This is an independent fork.** UniConvertor Next is a Python 3 port of
> [UniConvertor 2.0](https://github.com/sk1-project/uniconvertor) by Ihor E.
> Novikov and the sK1 Project. It is not made, endorsed or supported by the
> sK1 Project. Please report problems of this port
> [here](https://github.com/BigRixxie/uniconvertor-next/issues), not to the
> original authors.

**Status: alpha.** The conversion engine runs on Python 3.12 and 3.13 without
any Python 2 code. Its output is compared with files made by the original
application. See [docs/FORMATS.md](docs/FORMATS.md) for what is verified and
what is not.

## Example

```sh
uniconvertor drawing.svg drawing.pdf
uniconvertor drawing.svg drawing.fig
uniconvertor --format=PDF "clipart/*.svg" clipart_pdf/
```

Vector objects stay vector objects: Bezier curves, colors, gradients and
transparency are converted, not rasterized. All options are described in
[docs/CLI.md](docs/CLI.md).

## Installation

### Linux

There are no published packages yet, so UniConvertor Next is built from source.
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
git clone https://github.com/BigRixxie/uniconvertor-next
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
git clone https://github.com/BigRixxie/uniconvertor-next
cd uniconvertor-next
python -m build --wheel --no-isolation
python -m pip install --break-system-packages --no-deps dist/*.whl
uniconvertor --parts
```

There is no installer yet, see [ROADMAP.md](ROADMAP.md). macOS has not been
tested yet.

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
