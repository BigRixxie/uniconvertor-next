import atexit
import os
import shutil
import subprocess
import sys
import tempfile

import pytest

# shows what differs, not only the fact
pytest.register_assert_rewrite('compare')

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')


# Tests must neither use nor change preferences of the user. The package reads
# HOME when it is imported, so a fixture would be too late.
HOME = tempfile.mkdtemp(prefix='uc2-home-')
atexit.register(shutil.rmtree, HOME, ignore_errors=True)
os.environ['HOME'] = os.environ['USERPROFILE'] = HOME


@pytest.fixture(scope='session')
def convert():
    """Converts file in the test process, errors are raised as is"""
    import uc2
    from uc2.formats import get_loader, get_saver
    app = uc2.uc2_init()
    app.init_mngrs()
    # reference files contain name and version of the original application
    app.appdata.app_name = 'UniConvertor'
    app.appdata.version, app.appdata.revision = '2.0', 'rc5'

    def func(src, dst):
        loader = get_loader(str(src))
        assert loader, 'no loader for %s' % src
        doc = loader(app.appdata, str(src))
        get_saver(str(dst))(doc, str(dst))
        doc.close()
        with open(dst, 'rb') as fileptr:
            return fileptr.read()

    return func


@pytest.fixture
def cli(tmp_path):
    """Runs the application as a user does"""
    def func(*args, timeout=60):
        code = 'import uc2; uc2.uc2_run()'
        return subprocess.run(
            [sys.executable, '-c', code] + [str(arg) for arg in args],
            cwd=tmp_path, timeout=timeout, capture_output=True,
            encoding='utf-8', errors='replace')

    return func
