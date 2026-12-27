import os
import shutil
import subprocess
import sys

import pytest

from conftest import DATA
from uc2 import uc2conf

REFERENCE = os.path.join(DATA, 'reference')
EXTENSIONS = ['svg', 'sk2', 'sk1', 'sk', 'fig', 'cmx', 'cgm', 'dst', 'plt',
              'cdr', 'xar', 'wmf', 'pes', 'png']


def assert_clean_failure(result, output):
    assert result.returncode == 1, result.stdout + result.stderr
    assert 'ERROR' in result.stdout or 'not found' in result.stdout
    assert 'Traceback' not in result.stdout + result.stderr
    assert not os.path.exists(output)


@pytest.mark.parametrize('ext', EXTENSIONS)
@pytest.mark.parametrize('content', [b'', b'\0', b'just a text\n'])
def test_not_a_document(cli, tmp_path, ext, content):
    source = tmp_path / ('a.' + ext)
    source.write_bytes(content)
    assert_clean_failure(cli(source, 'b.pdf'), tmp_path / 'b.pdf')


def test_absent_file(cli, tmp_path):
    assert_clean_failure(cli('absent.svg', 'b.pdf'), tmp_path / 'b.pdf')


def test_unsupported_output(cli, tmp_path):
    result = cli(os.path.join(DATA, 'shapes.svg'), 'b.xyz')
    assert_clean_failure(result, tmp_path / 'b.xyz')
    assert 'unsupported' in result.stdout


def test_batch_reports_failure(cli, tmp_path):
    (tmp_path / 'bad.svg').write_text('<svg')
    good = os.path.join(DATA, 'shapes.svg')
    result = cli(good, 'bad.svg', 'out', '--format=PDF')
    assert result.returncode == 1
    assert os.listdir(tmp_path / 'out') == ['shapes.pdf']


def test_truncated_fig_does_not_hang(cli, tmp_path):
    with open(os.path.join(REFERENCE, 'shapes.fig'), 'rb') as fileptr:
        data = fileptr.read()
    (tmp_path / 'a.fig').write_bytes(data[:int(len(data) * .7)])
    assert_clean_failure(cli('a.fig', 'b.svg'), tmp_path / 'b.svg')


@pytest.mark.skipif(sys.platform != 'linux', reason='needs RLIMIT_AS')
def test_declared_size_does_not_take_memory(tmp_path):
    with open(os.path.join(REFERENCE, 'shapes.cmx'), 'rb') as fileptr:
        data = bytearray(fileptr.read())
    data[16:20] = b'\xf0\xff\xff\xff'  # size of the first chunk is 4 GB
    (tmp_path / 'a.cmx').write_bytes(data)
    code = '''import resource, uc2
from uc2.formats.cmx import cmx_loader
resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30))
app = uc2.uc2_init(); app.init_mngrs()
try:
    cmx_loader(app.appdata, 'a.cmx')
except MemoryError:
    raise SystemExit(3)
except Exception:
    pass'''
    result = subprocess.run([sys.executable, '-c', code], cwd=tmp_path,
                            capture_output=True, timeout=60)
    assert result.returncode == 0


@pytest.mark.parametrize('ext,template', [
    ('sk2', '##sK1 2 2\nobj(\'Document\')\n%s\nend()\n'),
    ('sk1', '##sK1 1 2\ndocument()\n%s\n'),
    ('sk', '##Sketch 1 2\ndocument()\n%s\n'),
    ('svg', '<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9">'
            '<rect width="5" height="5" transform="%s"/></svg>'),
])
def test_code_in_document_is_not_executed(cli, tmp_path, ext, template):
    # the original application executed content of these formats
    code = "__import__('os').mkdir('hacked')"
    (tmp_path / ('a.' + ext)).write_text(template % code)
    cli('a.' + ext, 'b.svg')
    assert not (tmp_path / 'hacked').exists()


@pytest.mark.parametrize('encoding', ['utf-8', 'utf-16', 'iso-8859-2',
                                      'windows-1251'])
def test_xml_encodings(convert, tmp_path, encoding):
    word = 'Привет' if encoding == 'windows-1251' else 'Zażółć'
    source = tmp_path / ('%s.svg' % word)  # path is not ASCII too
    source.write_text(
        '<?xml version="1.0" encoding="%s"?><svg width="99" height="99" '
        'xmlns="http://www.w3.org/2000/svg"><text x="1" y="50">%s</text>'
        '</svg>' % (encoding, word), encoding=encoding)
    from uc2.utils import pyliteral
    from base64 import b64encode
    data = convert(source, tmp_path / ('%s.sk2' % word))
    assert b64encode(word.encode()) in data \
        or pyliteral.dumps(word).encode() in data


def test_latin1_bytes_in_sk(convert, tmp_path):
    with open(os.path.join(REFERENCE, 'shapes.sk'), 'rb') as fileptr:
        data = fileptr.read().replace(b"layer('", b"layer('\xe9t\xe9 ", 1)
    (tmp_path / 'a.sk').write_bytes(data)
    assert convert(tmp_path / 'a.sk', tmp_path / 'a.svg').count(b'<path') > 5


def test_entity_bomb(cli, tmp_path):
    entities = '<!ENTITY a0 "%s">' % ('x' * 100) + ''.join(
        '<!ENTITY a%d "%s">' % (i, '&a%d;' % (i - 1) * 10)
        for i in range(1, 10))
    (tmp_path / 'a.svg').write_text(
        '<!DOCTYPE svg [%s]><svg xmlns="http://www.w3.org/2000/svg">'
        '<text>&a9;</text></svg>' % entities)
    assert_clean_failure(cli('a.svg', 'b.pdf', timeout=30), tmp_path / 'b.pdf')


def test_large_file(convert, tmp_path):
    source = tmp_path / 'a.svg'
    source.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="999" height="999">'
        + ''.join('<path d="M%d %d l5 5 0 -5z" fill="#123456"/>'
                  % (i % 990, i // 990) for i in range(20000)) + '</svg>')
    assert convert(source, tmp_path / 'a.fig').count(b'\n2 ') == 20000


def test_first_start_in_parallel(tmp_path):
    # every process creates color profiles in an empty home directory
    env = dict(os.environ, HOME=str(tmp_path), USERPROFILE=str(tmp_path))
    source = os.path.join(DATA, 'image.svg')
    processes = [subprocess.Popen(
        [sys.executable, '-c', 'import uc2; uc2.uc2_run()', source,
         str(tmp_path / ('%d.svg' % i))], env=env, stdout=subprocess.PIPE)
        for i in range(6)]
    for process in processes:
        process.communicate(timeout=60)
    assert [process.returncode for process in processes] == [0] * 6


def test_profile_is_used_by_another_process(tmp_path, monkeypatch):
    # Windows does not replace a file which another process reads
    def replace(source, target):
        shutil.copy(source, target)
        raise PermissionError(5, 'Access is denied', target)

    monkeypatch.setattr(os, 'replace', replace)
    uc2conf.UCData(None, str(tmp_path))
    names = os.listdir(tmp_path / '.config' / 'uc2' / 'profiles')
    assert names and all(name.endswith('.icm') for name in names)
