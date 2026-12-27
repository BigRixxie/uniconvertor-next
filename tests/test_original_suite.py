"""Runs unit tests of the original project with pytest"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'unit-tests'))

from _libimg_tests import TestCoreLibImgFunctions  # noqa: E402,F401
from cms_tests import TestCmsFunctions  # noqa: E402,F401
from image_tests import TestImageFunctions  # noqa: E402,F401
