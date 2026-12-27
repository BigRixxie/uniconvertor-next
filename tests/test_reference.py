"""Results must be the same as the original application makes"""
import glob
import os

import pytest

from compare import assert_same
from conftest import DATA

REFERENCE = os.path.join(DATA, 'reference')


def names(*path):
    return sorted(os.path.basename(item)
                  for item in glob.glob(os.path.join(REFERENCE, *path)))


def read(*path):
    with open(os.path.join(REFERENCE, *path), 'rb') as fileptr:
        return fileptr.read()


@pytest.mark.parametrize('name', names('*.*'))
def test_export(convert, tmp_path, name):
    base, ext = name.split('.')
    # name of the output is used inside FIG
    result = convert(os.path.join(DATA, base + '.svg'),
                     tmp_path / ('%s.svg.%s' % (base, ext)))
    # glyph outlines slightly depend on FreeType and Pango versions
    if base == 'text' and ext in ('cmx', 'dst', 'png'):
        assert abs(len(result) / len(read(name)) - 1) < 0.1
        return
    assert_same(ext, read(name), result, 2e-2 if base == 'text' else 1e-4)


@pytest.mark.parametrize('name', names('import', '*.svg'))
def test_import(convert, tmp_path, name):
    source = os.path.join(REFERENCE, 'import', name[:-4].replace('_', '.'))
    if not os.path.exists(source):
        source = os.path.join(REFERENCE, os.path.basename(source))
    result = convert(source, tmp_path / name)
    assert_same('svg', read('import', name), result)
