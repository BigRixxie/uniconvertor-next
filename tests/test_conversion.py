"""Checks what the converted files contain, without reference files"""
import io
import os
import re

import pytest
from PIL import Image

from compare import pdf_streams
from conftest import DATA

SHAPES = os.path.join(DATA, 'shapes.svg')
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">%s</svg>'


def test_svg_to_pdf_keeps_vectors(convert, tmp_path):
    data = convert(SHAPES, tmp_path / 'a.pdf')
    text = pdf_streams(data)
    assert data.startswith(b'%PDF-')
    assert b'/MediaBox [ 0 0 400 300 ]' in data
    assert len(re.findall(rb' c\s', text)) >= 20  # Bezier curves
    assert b'.2 .4 .8 rg' in text  # fill of the first rectangle
    assert re.search(rb'/ca \.5', data)  # transparency
    assert re.search(rb'/ShadingType 3', data)  # radial gradient
    assert b'/Subtype /Image' not in data  # nothing is rasterized


@pytest.mark.parametrize('faces,expected', [
    (['ExtraLight', 'Condensed', 'Book', 'Bold'], 'Book'),
    (['Light', 'Regular', 'Book'], 'Regular'), (['Medium'], 'Medium')])
def test_regular_face(faces, expected):
    from uc2 import libpango
    assert libpango.get_regular_face(faces) == expected


def test_svg_to_fig_keeps_vectors(convert, tmp_path):
    lines = convert(SHAPES, tmp_path / 'a.fig').decode().splitlines()
    assert lines[0].startswith('#FIG 3.2')
    assert any(line.startswith('0 32 #3366cc') for line in lines)
    assert any(re.match(r'[23] \d ', line) for line in lines)


def pixels(data, *points):
    image = Image.open(io.BytesIO(data)).convert('RGBA')
    return [image.getpixel(point) for point in points]


def is_close(color, expected):
    return all(abs(a - b) < 25 for a, b in zip(color, expected))


RECT = '<rect x="20" y="20" width="60" height="30" fill="url(#a)"/>'
GROUP = '<g transform="translate(20 20)"><path d="M0 0h60v30h-60z" ' \
        'fill="url(#a)"/></g>'
LINE = '<path d="M20 35h60" stroke="url(#a)" stroke-width="20"/>'
USER_SPACE = 'gradientUnits="userSpaceOnUse" x1="%d" x2="%d"'


@pytest.mark.parametrize('shape,attrs', [
    (RECT, ''), (RECT, 'x1="0%" x2="100%"'), (RECT, USER_SPACE % (20, 80)),
    (RECT, 'gradientTransform="translate(.5) scale(.5)" x1="-1" x2="1"'),
    (GROUP, ''), (GROUP, USER_SPACE % (0, 60)), (LINE, USER_SPACE % (20, 80))])
def test_linear_gradient(convert, tmp_path, shape, attrs):
    source = tmp_path / 'a.svg'
    source.write_text(SVG % (
        '<defs><linearGradient id="a" %s><stop offset="0" stop-color="red"/>'
        '<stop offset="1" stop-color="blue"/></linearGradient></defs>%s'
        % (attrs, shape)))
    convert(source, tmp_path / 'b.svg')
    for name in ('a.svg', 'b.svg'):  # the second one is our own SVG
        left, middle, right = pixels(
            convert(tmp_path / name, tmp_path / 'a.png'),
            (22, 35), (50, 35), (77, 35))
        assert is_close(left, (255, 0, 0, 255))
        assert is_close(middle, (128, 0, 128, 255))
        assert is_close(right, (0, 0, 255, 255))
    assert b'/ShadingType 2' in convert(source, tmp_path / 'a.pdf')


def test_radial_gradient_in_ellipse(convert, tmp_path):
    source = tmp_path / 'a.svg'
    source.write_text(SVG % (
        '<radialGradient id="a"><stop offset="0" stop-color="white"/><stop '
        'offset="1" stop-color="black"/></radialGradient>'
        '<ellipse cx="50" cy="50" rx="40" ry="20" fill="url(#a)"/>'))
    center, right, bottom = pixels(convert(source, tmp_path / 'a.png'),
                                   (50, 50), (70, 50), (50, 60))
    assert is_close(center, (250, 250, 250, 255))
    assert is_close(right, (128, 128, 128, 255))
    assert is_close(bottom, (128, 128, 128, 255))


def test_percent_sizes(convert, tmp_path):
    source = tmp_path / 'a.svg'
    source.write_text(SVG.replace('width', 'viewBox="0 0 50 50" width', 1) % (
        '<rect x="50%" width="50%" height="100%" fill="lime"/>'))
    outside, inside = pixels(convert(source, tmp_path / 'a.png'),
                             (45, 50), (95, 95))
    assert outside[3] == 0
    assert inside == (0, 255, 0, 255)


@pytest.mark.parametrize('dash', ['8 4', '8,4', '8, 4', '8px 4px'])
def test_dash_separators(convert, tmp_path, dash):
    source = tmp_path / 'a.svg'
    source.write_text(SVG % (
        '<path d="M0 0L90 90" stroke="red" stroke-dasharray="%s"/>' % dash))
    assert b'[8 4] 0 d' in pdf_streams(convert(source, tmp_path / 'a.pdf'))


def test_half_is_rounded_up():
    from uc2 import cms, utils
    assert cms.val_255([0.3]) == [77]  # 76.5, round() returns 76
    assert [utils.round_int(x) for x in (0.5, 2.5, -2.5, -0.4)] == [1, 3, -3, 0]


def test_text_survives_in_sk2(convert, tmp_path):
    from base64 import b64encode
    path = tmp_path / 'a.sk2'
    convert(os.path.join(DATA, 'text.svg'), path)
    result = convert(path, tmp_path / 'b.sk2')
    for text in ('Zażółć gęślą jaźń', 'Привет, мир', 'a < b & "c"'):
        assert b64encode(text.encode()) in result


def test_fig_with_text_to_svg(convert, tmp_path):
    source = os.path.join(DATA, 'reference', 'text.fig')
    assert convert(source, tmp_path / 'a.svg').count(b'<path') > 20
