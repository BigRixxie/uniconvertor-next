"""
Checks an installed application: converts files with it and compares the
results with files made by the original UniConvertor. The application gets a
clean environment, so it cannot use libraries of the build machine.

Usage: python packaging/check_app.py PATH_TO_UNICONVERTOR
Needs Pillow. Fonts of the system are not known, so text is not compared.
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'tests' / 'data'
REFERENCE = DATA / 'reference'
IMAGES = ROOT / 'tests' / 'unit-tests' / 'image_tests' / 'image_data'
sys.path.insert(0, str(ROOT / 'tests'))

from PIL import Image  # noqa: E402

from compare import assert_same  # noqa: E402


def clean_env(home):
    env = {'HOME': home, 'USERPROFILE': home}
    if os.name == 'nt':
        root = os.environ['SYSTEMROOT']
        env.update(SYSTEMROOT=root, WINDIR=root, TEMP=home, TMP=home,
                   PATH=root + r'\System32;' + root)
    else:
        env.update(PATH='/usr/bin:/bin', LANG='C.UTF-8')
    return env


def main(app):
    count = 0
    with tempfile.TemporaryDirectory() as tmp:
        env = clean_env(tmp)

        def run(*args, status=0):
            result = subprocess.run([app, *map(str, args)], env=env, cwd=tmp,
                                    capture_output=True, timeout=120)
            output = (result.stdout + result.stderr).decode(errors='replace')
            assert result.returncode == status, (args, output)
            return output

        def convert(source, target):
            nonlocal count
            path = Path(tmp) / target
            run(source, path)
            assert path.stat().st_size, target
            count += 1
            return path

        print(run('--parts'))
        assert 'SVG' in run('--help')

        for ext in ('svg', 'pdf', 'fig', 'plt', 'dst', 'sk2', 'png'):
            new = convert(DATA / 'shapes.svg', 'shapes.svg.' + ext)
            old, new = [re.sub(rb'UniConvertor( Next)? 2\.[\w.]+', b'', data)
                        for data in ((REFERENCE / ('shapes.' + ext))
                                     .read_bytes(), new.read_bytes())]
            assert_same(ext, old, new)
        # length of the application name changes these files
        convert(DATA / 'shapes.svg', 'shapes.cmx')
        convert(DATA / 'shapes.svg', 'shapes.cgm')
        for name in ('Star.pes', 'fish.wmf'):
            new = convert(DATA / 'samples' / name, name + '.svg')
            old = REFERENCE / 'samples' / (name + '.svg')
            assert_same('svg', old.read_bytes(), new.read_bytes())
        convert(DATA / 'samples' / 'pb-poi.cdr', 'cdr.pdf')

        # text: something is drawn
        image = Image.open(convert(DATA / 'text.svg', 'text.png'))
        assert image.convert('RGBA').getchannel('A').getbbox()

        # formats which are read by Pillow and by ImageMagick
        for source in sorted(IMAGES.glob('*.*')):
            if source.name != 'type_lab.tif':  # not supported
                convert(source, source.name + '.pdf')

        # names which are not ASCII, and a clear failure
        name = Path(tmp) / 'Zażółć gęślą.svg'
        name.write_bytes((DATA / 'shapes.svg').read_bytes())
        convert(name, 'wynik jaźń.pdf')
        (Path(tmp) / 'bad.svg').write_bytes(b'not a drawing')
        run('bad.svg', 'bad.pdf', status=1)
        assert not (Path(tmp) / 'bad.pdf').exists()
    print('%d conversions are correct' % count)


if __name__ == '__main__':
    main(os.path.abspath(sys.argv[1]))
