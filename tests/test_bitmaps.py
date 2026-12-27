import io

import pytest
from PIL import Image

# format of Pillow, extension, mode, allowed difference of lossy formats
FORMATS = [('PNG', 'png', 'RGBA', 0), ('JPEG', 'jpg', 'RGB', 12),
           ('JPEG', 'jpg', 'CMYK', 12), ('JPEG2000', 'jp2', 'RGB', 12),
           ('TIFF', 'tif', 'RGB', 0), ('GIF', 'gif', 'P', 0),
           ('BMP', 'bmp', 'RGB', 0), ('PCX', 'pcx', 'RGB', 0),
           ('PPM', 'ppm', 'RGB', 0), ('XBM', 'xbm', '1', 50),
           ('WEBP', 'webp', 'RGB', 12)]


@pytest.mark.parametrize('name,ext,mode,limit', FORMATS)
def test_import(convert, tmp_path, name, ext, mode, limit):
    image = Image.new('RGB', (40, 30), 'white')
    image.paste('black', (20, 0, 40, 30))
    if mode not in ('1', 'CMYK'):
        image.paste('red', (0, 15, 20, 30))
    path = tmp_path / ('a.' + ext)
    image.convert(mode).save(path, name)
    result = Image.open(io.BytesIO(convert(path, tmp_path / 'b.png')))
    assert result.size == image.size
    result = result.convert('RGB')
    for point in ((5, 5), (35, 5), (5, 25), (35, 25)):
        difference = [abs(a - b) for a, b in zip(
            result.getpixel(point), image.getpixel(point))]
        # black of CMYK is not pure black in RGB, and 1 bit pictures are
        # painted with default ink of the application, which is dark gray
        assert max(difference) <= (60 if mode == 'CMYK' else limit)
    assert b'/Subtype /Image' in convert(path, tmp_path / 'b.pdf')
