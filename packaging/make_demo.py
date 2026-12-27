"""
Makes docs/images/demo.gif. Commands are really run and their output is shown.
Results are drawn by other programs: librsvg and Poppler.

Usage: python3 make_demo.py OUTPUT.gif
Needs the installed uniconvertor-next package, librsvg2-bin, poppler-utils,
python3-pil and fonts-dejavu-core.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DATA = Path(__file__).resolve().parent.parent / 'tests' / 'data'
FONTS = '/usr/share/fonts/truetype/dejavu/'
SIZE = (760, 470)
TOP = 104  # height of the terminal
SCENES = [
    # command, pictures: file, title, zoom, center of the zoom
    ('uniconvertor shapes.svg shapes.pdf',
     [('shapes.svg', 'shapes.svg (input)', 1, None),
      ('shapes.pdf', 'shapes.pdf (result)', 1, None)]),
    ('uniconvertor fish.wmf fish.svg',
     [('fish.svg', 'fish.svg (result)', 1, None),
      ('fish.svg', 'the same file, 6x: still vector', 6, (0.86, 0.17))]),
    ('uniconvertor Star.pes Star.svg',
     [('Star.svg', 'Star.svg (result)', 1, None),
      ('Star.svg', 'embroidery stitches, 6x', 6, (0.5, 0.2))]),
]


def draw_file(path, zoom, center, box):
    """Picture of the file in the box, or its enlarged part"""
    width = 330 * zoom
    target = path.with_suffix('.%d%s.png' % (zoom, path.suffix))
    if path.suffix == '.pdf':
        subprocess.run(['pdftoppm', '-png', '-singlefile', '-scale-to-x',
                        str(width), '-scale-to-y', '-1', path,
                        target.with_suffix('')], check=True)
    else:
        subprocess.run(['rsvg-convert', '-a', '-w', str(width), '-h',
                        str(270 * zoom), path, '-o', target], check=True)
    image = Image.open(target).convert('RGBA')
    if center:
        x, y = [int(size * part) for size, part in zip(image.size, center)]
        half = [size // 2 for size in box]
        image = image.crop((x - half[0], y - half[1],
                            x + half[0], y + half[1]))
    result = Image.new('RGBA', box, 'white')
    result.alpha_composite(image, ((box[0] - image.width) // 2,
                                   (box[1] - image.height) // 2))
    return result.convert('RGB')


def main(output):
    mono = ImageFont.truetype(FONTS + 'DejaVuSansMono.ttf', 17)
    sans = ImageFont.truetype(FONTS + 'DejaVuSans.ttf', 15)
    frames, times = [], []

    def add(text, pictures, time):
        frame = Image.new('RGB', SIZE, '#eceff1')
        draw = ImageDraw.Draw(frame)
        draw.rectangle((0, 0, SIZE[0], TOP), '#1e272c')
        draw.multiline_text((16, 14), text, '#e8f0f2', mono, spacing=6)
        for index, (picture, title) in enumerate(pictures):
            x = 20 + index * 370
            frame.paste(picture, (x, TOP + 46))
            draw.rectangle((x - 1, TOP + 45, x + 350, TOP + 46 + 290),
                           outline='#90a4ae')
            draw.text((x, TOP + 18), title, '#263238', sans)
        frames.append(frame)
        times.append(time)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name in ('shapes.svg', 'samples/fish.wmf', 'samples/Star.pes'):
            shutil.copy(DATA / name, work)
        for command, pictures in SCENES:
            for end in range(0, len(command) + 1, 2):
                add('$ ' + command[:end] + '\u2588', [], 50)
            result = subprocess.run(command.split(), cwd=work, check=True,
                                    capture_output=True, text=True)
            files = command.split()[1:]
            listing = subprocess.run(['ls', '-sh1', *files], cwd=work,
                                     check=True, capture_output=True,
                                     text=True)
            text = '$ %s\n%s$ ls -sh1 %s\n%s' % (
                command, result.stdout + result.stderr, ' '.join(files),
                listing.stdout)
            add(text, [(draw_file(work / name, zoom, center, (350, 290)),
                        title) for name, title, zoom, center in pictures],
                3500)
    frames = [frame.quantize(255)
              for frame in frames]
    frames[0].save(output, save_all=True, append_images=frames[1:],
                   duration=times, loop=0, optimize=True)


if __name__ == '__main__':
    main(sys.argv[1])
