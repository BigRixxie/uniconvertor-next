"""
Comparison of converted files with the output of the original application.

Files in data/reference were made by UniConvertor 2.0rc5 on Python 2.7.
Text of a file must be the same, numbers may differ by TOLERANCE.
"""
import base64
import io
import re
import xml.etree.ElementTree as ElementTree
import zlib

from PIL import Image, ImageChops

TOLERANCE = 1e-4
NUMBER = re.compile(rb'-?\d+\.?\d*(?:e-?\d+)?')
BASE64 = re.compile(rb'[A-Za-z0-9+/]{60,}[A-Za-z0-9+/=\s]*')


def pdf_streams(data):
    ret = []
    for item in re.findall(rb'stream\r?\n(.*?)\s*endstream', data, re.S):
        if item.endswith(b'~>'):
            item = base64.a85decode(item[:-2])
        try:
            item = zlib.decompress(item)
        except zlib.error:
            pass
        ret.append(item)
    assert ret, 'no content in PDF'
    return b'\n'.join(ret)


def svg_text(data):
    # order of attributes and style items is free, id is random
    data = re.sub(rb' id="[0-9a-f]{8}-[0-9a-f-]{27}"', b'', data)
    data = re.sub(rb'style="([^"]*)"', lambda m: b'style="' + b';'.join(
        sorted(filter(None, m.group(1).split(b';')))) + b'"', data)
    data = re.sub(rb'<!--.*?-->', b'', data, flags=re.S)
    return ElementTree.canonicalize(data.decode(), strip_text=True).encode()


def sk2_text(data):
    # order of properties is free, the header has a preview and its size
    data = data[data.index(b"obj('Document')"):]
    return b'\n'.join(sorted(data.splitlines()))


def sk_text(data):
    # bitmap ids are memory addresses
    return re.sub(rb'^(bm|im)\(.*$', rb'\1', data, flags=re.M)


PREPARE = {'pdf': pdf_streams, 'svg': svg_text, 'sk2': sk2_text,
           'sk': sk_text, 'sk1': sk_text}


def assert_same(ext, reference, result, tolerance=TOLERANCE, absolute=0.0):
    if ext == 'png':
        images = [Image.open(io.BytesIO(item)).convert('RGBA')
                  for item in (reference, result)]
        assert images[0].size == images[1].size
        diff = ImageChops.difference(*images)
        assert max(high for _low, high in diff.getextrema()) <= 2
        return
    if ext == 'cmx':
        # preview bitmap before the page data depends on Pillow version
        reference, result = [item[item.index(b'page'):]
                             for item in (reference, result)]
    if ext == 'dst':  # title is a name of the source file
        reference, result = reference[20:], result[20:]
    if ext in ('cmx', 'cgm', 'dst'):
        assert reference == result
        return
    texts = []
    for item in (reference, result):
        item = PREPARE.get(ext, bytes)(item)
        # compressed pictures depend on zlib, pixels are checked with PNG
        texts.append(BASE64.sub(b'BASE64', item))
    if texts[0] == texts[1]:  # binary data may look like huge numbers
        return
    first, second = [NUMBER.sub(b'#', item) for item in texts]
    assert first == second
    for one, two in zip(*[NUMBER.findall(item) for item in texts]):
        one, two = float(one), float(two)
        assert abs(one - two) <= max(absolute, tolerance * max(1.0, abs(one)))
