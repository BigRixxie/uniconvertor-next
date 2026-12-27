"""Start of the frozen application"""
import os
import sys

# Pictures which Pillow cannot read are opened by modules of ImageMagick.
# They are looked for in the build directory of MSYS2 by default.
MAGICK = os.path.join(sys._MEIPASS, 'ImageMagick')
os.environ['MAGICK_CONFIGURE_PATH'] = MAGICK
os.environ['MAGICK_CODER_MODULE_PATH'] = os.path.join(MAGICK, 'coders')
os.environ['MAGICK_FILTER_MODULE_PATH'] = os.path.join(MAGICK, 'filters')

for stream in (sys.stdout, sys.stderr):
    if stream is not None:
        stream.reconfigure(errors='replace')  # code page of the console

import uc2  # noqa: E402

uc2.uc2_run()
