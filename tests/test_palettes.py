import importlib
import os

import pytest

from conftest import DATA

FORMATS = ['skp', 'gpl', 'scribus_pal', 'soc', 'cpl', 'corel_pal', 'ase',
           'aco', 'jcw']


@pytest.fixture(scope='module')
def appdata():
    import uc2
    app = uc2.uc2_init()
    app.init_mngrs()
    return app.appdata


def func(fmt, name):
    module = importlib.import_module('uc2.formats.' + fmt)
    return getattr(module, '%s_%s' % (fmt, name))


def load(appdata, fmt, path):
    module = importlib.import_module('uc2.formats.' + fmt)
    assert getattr(module, 'check_' + fmt)(str(path))
    return func(fmt, 'loader')(appdata, str(path), convert=True)


@pytest.mark.parametrize('fmt', FORMATS)
def test_round_trip(appdata, tmp_path, fmt):
    source = tmp_path / 'a.skp'
    source.write_text('''##sK1 palette
palette()
set_name('Zażółć')
color(['RGB', [1.0, 0.2, 0.4], 1.0, 'Red', ''])
color(['CMYK', [0.1, 0.2, 0.3, 0.4], 1.0, 'Mix', ''])
color(['SPOT', [[0.1, 0.5, 0.9], [0.9, 0.5, 0.0, 0.0]], 1.0, 'Spot', 'Lib'])
palette_end()
''', encoding='utf-8')
    path = tmp_path / ('b.' + fmt)
    func(fmt, 'saver')(load(appdata, 'skp', source), str(path),
                       translate=False, convert=True)
    colors = load(appdata, fmt, path).model.colors
    assert len(colors) == 3
    assert [color[3] for color in colors] == ['Red', 'Mix', 'Spot']
    rgb = appdata.app.default_cms.get_rgb_color255(colors[0])
    assert max(abs(a - b) for a, b in zip(rgb, (255, 51, 102))) <= 1


@pytest.mark.parametrize('fmt', FORMATS[:-1])
def test_original_files(appdata, fmt):
    path = os.path.join(DATA, 'palettes', 'colors.' + fmt)
    colors = load(appdata, fmt, path).model.colors
    assert [color[3] for color in colors] == ['Red', 'cmyk one', 'grey']
