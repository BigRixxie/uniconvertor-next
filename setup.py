"""Native extensions of UniConvertor. The rest is configured in pyproject.toml"""

import shlex
import subprocess
import sys

import cairo
from setuptools import Extension, setup


def pkg_config(*packages):
    """Returns Extension arguments for the system libraries"""
    try:
        flags = shlex.split(subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', *packages], text=True))
    except (OSError, subprocess.CalledProcessError) as e:
        sys.exit('Development files of %s are required (see README.md): %s'
                 % (', '.join(packages), e))
    libs = [item for item in flags if item[:2] in ('-l', '-L')]
    return {'extra_compile_args': [i for i in flags if i not in libs],
            'extra_link_args': libs}


def extension(name, *packages, pycairo=False, macros=()):
    path = 'src/uc2/%s.c' % name.replace('.', '/')
    return Extension('uc2.' + name, [path], define_macros=list(macros),
                     depends=['src/uc2/capsule.h'],
                     include_dirs=[cairo.get_include()] if pycairo else [],
                     **pkg_config(*packages))


magick_version = subprocess.run(['pkg-config', '--modversion', 'MagickWand'],
                                capture_output=True, text=True).stdout
magick_macros = [('UC2_IMAGEMAGICK_6', '1')] \
    if magick_version.startswith('6') else []

setup(ext_modules=[
    extension('cms._cms', 'lcms2'),
    extension('libcairo._libcairo', 'cairo', pycairo=True),
    extension('libimg._libimg', 'MagickWand', macros=magick_macros),
    extension('libpango._libpango', 'pangocairo', pycairo=True),
])
