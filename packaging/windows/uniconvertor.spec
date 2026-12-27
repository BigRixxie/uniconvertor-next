# PyInstaller: a directory with the application, Python and all libraries
import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

MINGW = Path(os.environ['MINGW_PREFIX_WIN'])
ROOT = Path(SPECPATH).parent.parent

magick = next((MINGW / 'lib').glob('ImageMagick-7*'))
coders = next(magick.glob('modules-*/coders'))
# Modules which need network, printers, video, fonts or big libraries are left
# out. The rest opens everything listed in docs/FORMATS.md.
CODERS = '''bmp cmyk gif gray icon inline jp2 jpeg miff mono pcx png pnm psd
    rgb sgi tga tiff webp xbm xcf xpm'''.split()
binaries = []
for name in CODERS:
    module = coders / (name + '.dll')
    if not module.exists():
        raise SystemExit('No module of ImageMagick: %s' % module)
    binaries.append((str(module), 'ImageMagick/coders'))
    if (coders / (name + '.la')).exists():
        binaries.append((str(coders / (name + '.la')), 'ImageMagick/coders'))

config = [(str(path), 'ImageMagick')
          for folder in ((MINGW / 'etc').glob('ImageMagick-7*'),
                         (MINGW / 'share').glob('ImageMagick-7*'))
          for parent in folder for path in parent.glob('*.xml')
          if path.name in ('colors.xml', 'english.xml', 'locale.xml',
                           'policy.xml', 'quantization-table.xml')]

analysis = Analysis(
    [str(Path(SPECPATH) / 'launcher.py')], binaries=binaries, datas=config,
    hiddenimports=collect_submodules('uc2', on_error='raise',
                                     filter=lambda n: 'libtrace' not in n)
    + collect_submodules('reportlab.pdfbase'),
    excludes=['tkinter', 'numpy', 'test', 'unittest', 'pydoc_data', 'PyQt5',
              'PyQt6', 'PySide6', 'matplotlib', 'IPython', 'lxml',
              'PIL._avif'])  # 25 MB of video codecs
archive = PYZ(analysis.pure)
program = EXE(archive, analysis.scripts, exclude_binaries=True,
              name='uniconvertor', console=True, upx=False,
              icon=str(ROOT / 'resources' / 'icon' / 'uc2.ico'))
COLLECT(program, analysis.binaries, analysis.datas, upx=False,
        name='uniconvertor')
