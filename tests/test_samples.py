"""Import of real files and of records which the real files revealed"""
import io
import os
import re
import struct
import zipfile
import zlib

import pytest
from PIL import Image

from compare import assert_same
from conftest import DATA

SAMPLES = os.path.join(DATA, 'samples')
PT = 72 / 254000  # CDR unit in points


def to_image(data):
    image = Image.open(io.BytesIO(data)).convert('RGBA')
    back = Image.new('RGBA', image.size, 'white')
    back.alpha_composite(image)
    return back.convert('RGB')


def is_close(color, expected, tolerance=12):
    return all(abs(a - b) <= tolerance for a, b in zip(color, expected))


@pytest.mark.parametrize('name', ['Star.pes', 'fish.wmf'])
def test_same_as_original(convert, tmp_path, name):
    new = convert(os.path.join(SAMPLES, name), tmp_path / 'a.svg')
    path = os.path.join(DATA, 'reference', 'samples', name + '.svg')
    with open(path, 'rb') as fileptr:
        assert_same('svg', fileptr.read(), new)


def test_wmf_same_as_original_with_text(convert, tmp_path):
    new = convert(os.path.join(SAMPLES, 'shapes.wmf'), tmp_path / 'a.svg')
    # the original loses the text: background, then six letters
    text = re.search(rb'\t<path style="fill:#ffffff.*?</g>\n\t</g>\n', new, re.S)
    assert text and text[0].count(b'fill:#008800') == 6
    path = os.path.join(DATA, 'reference', 'samples', 'shapes.wmf.svg')
    with open(path, 'rb') as fileptr:
        assert_same('svg', fileptr.read(), new.replace(text[0], b''))


def test_cdr_x6(convert, tmp_path):
    name = os.path.join(SAMPLES, 'pb-poi.cdr')
    image = to_image(convert(name, tmp_path / 'a.png'))
    assert image.size == (595, 841)
    assert is_close(image.getpixel((297, 160)), (87, 89, 89))  # ring
    assert is_close(image.getpixel((512, 308)), (255, 255, 255))  # dot
    assert is_close(image.getpixel((297, 5)), (255, 255, 255))
    # bitmap in the center is colored and its mask is transparent
    center = image.crop((200, 240, 400, 590))
    colors = [color for _count, color in center.getcolors(100000)]
    assert any(is_close(color, (255, 0, 0)) for color in colors)
    assert is_close(image.getpixel((150, 420)), (255, 255, 255))


def test_wmf_bitmap(convert, tmp_path):
    name = os.path.join(SAMPLES, 'testWMF.wmf')
    image = to_image(convert(name, tmp_path / 'a.png')).convert('L')
    dark = image.point(lambda value: 255 * (value < 100)).getbbox()
    assert dark and dark[2] - dark[0] > image.width / 2  # Hello World!


# --- CDR X5: ZIP with compressed RIFF

def pack(items, sizes):
    ret = b''
    for tag, data in items:
        if isinstance(data, list):
            body = tag + pack(data, sizes)
            tag = b'LIST'
        else:
            body = data
        sizes.append(len(body))
        ret += tag + struct.pack('<I', len(sizes) - 1) + body
        ret += b'\0' * (len(body) % 2)
    return ret


def loda(obj_type, args):
    start = 20 + 8 * len(args)
    offsets, body = [], b''
    for _key, data in args:
        offsets.append(start + len(body))
        body += data
    keys = [key for key, _data in args][::-1]
    count = len(args)
    head = struct.pack('<5I', start + len(body), count, 20, 20 + 4 * count,
                       obj_type)
    return head + struct.pack('<%dI' % (2 * count), *offsets, *keys) + body


def outline(ident, width, color):
    # sections with data unknown to the importer go before the outline
    line = struct.pack('<3HI', 2, 0, 0, width) + b'\0' * 54
    line += struct.pack('<2HI', 5, 5, 0) + color + b'\0' * 54
    return ident + struct.pack('<2I', 5, 48) + b'\0' * 48 + \
        struct.pack('<2I', 3, 4) + b'\0' * 4 + \
        struct.pack('<2I', 1, len(line)) + line


def fill(ident, color):
    return ident + b'\0' * 8 + b'\1' + b'\0' * 14 + \
        struct.pack('<2HI', 5, 5, 0) + color + b'\0' * 20


def obj(obj_type, coords, x, y, fill_id):
    trafo = b'\0' * 40 + struct.pack('<6d', 1, 0, x, 0, 1, y)
    data = loda(obj_type, [(200, b'STYL'), (30, coords), (20, fill_id)])
    return b'obj ', [(b'lgob', [(b'loda', data),
                                (b'trfl', [(b'trfd', trafo)])])]


def make_x5(path):
    name = 'Default'.encode('utf-16-le')
    styles = struct.pack('<2I', 1, 1) + b'FSTY' + b'\0' * 4 + b'FIL1' + \
        b'\0' * 48 + struct.pack('<I', 1) + b'OSTY' + b'\0' * 4 + b'OUT1' + \
        b'junk' + b'STYL' + struct.pack('<4I', 0, 1, 1, 7) + name + \
        b'FSTY' + b'OSTY'
    rect = struct.pack('<4d', 1000000, -500000, .5, 1) + b'\0' * 96
    ellipse = struct.pack('<2i3I', 400000, 400000, 0, 0, 0)
    layer = b'layr', [
        (b'lgob', [(b'loda', loda(0, []))]),
        obj(1, rect, -600000, 900000, b'FIL2'),
        obj(2, ellipse, 100000, -400000, b'FIL2')]
    page = b'gobj', [layer]
    sizes = []
    stream = pack([
        (b'doc ', [
            (b'mcfg', b'\0' * 12 + struct.pack('<2I', 2100000, 2970000)),
            (b'fild', fill(b'FIL1', b'\0\0\0\0')),
            (b'fild', fill(b'FIL2', b'\xff\0\0\0')),
            (b'outl', outline(b'OUT1', 20000, b'\0\0\xff\0')),
            (b'LIST', b'stlt' + styles)]),
        (b'page', [(b'gobj', [])]), (b'page', [page])], sizes)
    data = zlib.compress(stream)
    blocks = zlib.compress(struct.pack('<%dI' % len(sizes), *sizes))
    body = b'cmpr' + struct.pack('<4I', len(data) + 8, len(stream),
                                 len(blocks) + 8, 4 * len(sizes))
    body += b'CPng\1\0\4\0' + data
    body += b'CPng\1\0\4\0' + blocks
    riff = b'CDRFvrsn' + struct.pack('<IH', 2, 1500) + \
        b'LIST' + struct.pack('<I', len(body)) + body
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('content/riffData.cdr',
                         b'RIFF' + struct.pack('<I', len(riff)) + riff)


def test_cdr_x5(convert, tmp_path):
    make_x5(tmp_path / 'a.cdr')
    svg = convert(tmp_path / 'a.cdr', tmp_path / 'a.svg').decode()
    assert svg.count('fill:#0000ff') == 2
    # outline is defined only by the style
    assert svg.count('stroke:#ff0000') == 2
    widths = re.findall(r'stroke-width:([\d.]+)', svg)
    assert [float(item) for item in widths] == \
        pytest.approx([20000 * PT] * 2, abs=.01)
    image = to_image(convert(tmp_path / 'a.cdr', tmp_path / 'a.png'))
    center = image.width / 2, image.height / 2

    def pixel(x, y):
        return image.getpixel((int(center[0] + x * PT),
                               int(center[1] - y * PT)))
    assert is_close(pixel(-350000, 650000), (0, 0, 255))
    assert is_close(pixel(50000, 650000), (255, 255, 255))  # scale is used
    assert is_close(pixel(300000, -200000), (0, 0, 255))
    assert is_close(pixel(120000, -380000), (255, 255, 255))  # not a rectangle


def test_truncated_cdr(cli, tmp_path):
    make_x5(tmp_path / 'x5.cdr')
    with zipfile.ZipFile(tmp_path / 'x5.cdr') as archive:
        data = archive.read('content/riffData.cdr')
    # old versions are not archives
    (tmp_path / 'a.cdr').write_bytes(data[:8] + b'CDRD' + data[12:22])
    cli('a.cdr', 'a.svg', timeout=20)  # used to be endless


def test_zip_is_not_cdr(cli, tmp_path):
    with zipfile.ZipFile(tmp_path / 'a.cdr', 'w') as archive:
        archive.writestr('a.txt', 'text')
    result = cli('a.cdr', 'a.svg')
    assert result.returncode
    assert not (tmp_path / 'a.svg').exists()


# --- WMF records

def wmf(*records):
    body = b''
    for func, data in records + ((0, b''),):
        body += struct.pack('<IH', 3 + len(data) // 2, func) + data
    size = max(3 + len(data) // 2 for _func, data in records)
    head = struct.pack('<IH4hHI', 0x9ac6cdd7, 0, 0, 0, 200, 100, 72, 0)
    head += struct.pack('<H', 0)
    return head + struct.pack('<3HI2HI', 1, 9, 0x300, 9 + len(body) // 2, 0,
                              size, 0)[:18] + body


WINDOW = (0x020b, struct.pack('<2h', 0, 0)), (0x020c, struct.pack('<2h', 100, 200))
SPACING = struct.pack('<4h', 5, 5, 5, 5)


@pytest.mark.parametrize('record', [
    (0x0521, struct.pack('<h', 4) + b'Text' + struct.pack('<2h', 20, 30)),
    (0x0a32, struct.pack('<4h', 20, 30, 4, 0) + b'Text'),
    (0x0a32, struct.pack('<4h', 20, 30, 4, 0) + b'Text' + SPACING),
    (0x0a32, struct.pack('<8h', 20, 30, 4, 4, 0, 0, 90, 90) + b'Text')])
def test_wmf_text(convert, tmp_path, record):
    (tmp_path / 'a.wmf').write_bytes(wmf(*WINDOW, record))
    data = convert(tmp_path / 'a.wmf', tmp_path / 'a.sk2').decode()
    assert repr('Text') in data or 'VGV4dA==' in data


@pytest.mark.parametrize('func,head', [
    (0x0f43, struct.pack('<IH8h', 0, 0, 2, 2, 0, 0, 80, 160, 10, 20)),
    (0x0b41, struct.pack('<I8h', 0, 2, 2, 0, 0, 80, 160, 10, 20)),
    (0x0940, struct.pack('<I6h', 0, 0, 0, 80, 160, 10, 20))])
def test_wmf_palette_bitmap(convert, tmp_path, func, head):
    palette = b'\0\0\xff\0' + b'\0\xff\0\0' + b'\xff\0\0\0'
    size = 160, 80
    dib = struct.pack('<I2i2H6I', 40, *size, 1, 8, 0, 0, 0, 0, 3, 0) + palette
    if func != 0x0940:
        size = 2, 2
        dib = dib[:4] + struct.pack('<2i', *size) + dib[12:]
    half = size[0] // 2
    rows = [bytes([1] * half + [2] * half), bytes([0] * half * 2)]
    dib += b''.join(row.ljust((size[0] + 3) // 4 * 4, b'\0')
                    for row in rows for _i in range(size[1] // 2))
    (tmp_path / 'a.wmf').write_bytes(wmf(*WINDOW, (func, head + dib)))
    image = to_image(convert(tmp_path / 'a.wmf', tmp_path / 'a.png'))
    k = image.width / 200
    colors = [image.getpixel((int(x * k), int(y * k)))
              for x, y in ((60, 15), (30, 80), (170, 80), (5, 5))]
    assert colors == [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 255)]


def test_wmf_without_size_keeps_proportions(convert, tmp_path):
    # placeable header is 22 bytes
    (tmp_path / 'a.wmf').write_bytes(wmf(*WINDOW)[22:])
    image = to_image(convert(tmp_path / 'a.wmf', tmp_path / 'a.png'))
    assert image.width / image.height == pytest.approx(2, abs=.02)


def test_wmf_restore(convert, tmp_path):
    def brush(color):
        return 0x02fc, struct.pack('<HIH', 0, color, 0)

    def rect(x):
        return 0x041b, struct.pack('<4h', 60, x + 40, 20, x)
    (tmp_path / 'a.wmf').write_bytes(wmf(
        *WINDOW, brush(0xff), brush(0xff00), (0x012d, struct.pack('<h', 0)),
        (0x001e, b''), (0x012d, struct.pack('<h', 1)), rect(20),
        (0x0127, struct.pack('<h', -1)), rect(120)))
    image = to_image(convert(tmp_path / 'a.wmf', tmp_path / 'a.png'))
    k = image.width / 200
    assert image.getpixel((int(40 * k), int(40 * k))) == (0, 255, 0)
    assert image.getpixel((int(140 * k), int(40 * k))) == (255, 0, 0)


# --- Gradients which other importers than SVG create

@pytest.mark.parametrize('alpha', [1.0, .5])
@pytest.mark.parametrize('ext', ['svg', 'pdf'])
def test_gradient_of_mixed_colors(convert, tmp_path, ext, alpha):
    import uc2
    from uc2 import sk2const, uc2const
    from uc2.formats import get_saver
    from uc2.formats.sk2 import sk2_model
    from uc2.formats.sk2.sk2_presenter import SK2_Presenter
    app = uc2.uc2_init()
    app.init_mngrs()
    doc = SK2_Presenter(app.appdata)
    stops = [[0.0, [uc2const.COLOR_RGB, [1.0, 0.0, 0.0], alpha, '']],
             [1.0, [uc2const.COLOR_CMYK, [1.0, 0.0, 0.0, 0.0], 1.0, '']]]
    gradient = [sk2const.GRADIENT_LINEAR, [[0.0, 0.0], [100.0, 0.0]], stops,
                sk2const.GRADIENT_EXTEND_PAD]
    style = [[sk2const.FILL_EVENODD, sk2const.FILL_GRADIENT, gradient],
             [], [], []]
    layer = doc.methods.get_layer(doc.methods.get_page())
    rect = sk2_model.Rectangle(doc.config, layer, [0.0, 0.0, 100.0, 50.0],
                               style=style)
    rect.fill_trafo = []  # XAR import leaves it empty
    doc.methods.append_object(rect, layer)
    doc.update()
    path = tmp_path / ('a.' + ext)
    get_saver(str(path))(doc, str(path))
    data = path.read_bytes()
    assert (b'linearGradient' if ext == 'svg' else b'%%EOF') in data
    assert len(data) > 800


def test_cmx_32bit_is_refused(convert, tmp_path):
    source = os.path.join(DATA, 'reference', 'shapes.cmx')
    with open(source, 'rb') as fileptr:
        data = bytearray(fileptr.read())
    assert data[12:16] == b'cont'
    data[12 + 60:12 + 62] = b'4\0'  # size of coordinates
    (tmp_path / 'a.cmx').write_bytes(data)
    with pytest.raises(ValueError, match='32-bit CMX'):
        convert(tmp_path / 'a.cmx', tmp_path / 'a.svg')
