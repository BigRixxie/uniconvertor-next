# -*- coding: utf-8 -*-
#
#  Copyright (C) 2012 by Ihor E. Novikov
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License
#  as published by the Free Software Foundation, either version 3
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.

import logging
from copy import deepcopy

from PIL import Image

from uc2 import libgeom, sk2const
from uc2.formats.sk2 import sk2_model
from uc2.sk2const import FILL_EVENODD, FILL_SOLID, STROKE_MIDDLE
from uc2.utils import dword2py_int

LOG = logging.getLogger(__name__)


class CDR_to_SK2_Translator:
    default_style = None
    parent_stack = []
    page_counter = 0

    stroke_props = {}
    fill_props = {}
    font_props = {}

    def translate(self, cdr_doc, sk2_doc):
        self.pdxf_doc = sk2_doc
        self.methods = sk2_doc.methods
        self.methods.delete_pages()
        self.stroke_props = {}
        self.fill_props = {}
        self.font_props = {}
        self.bitmaps = {}
        self.style_table = None
        self.parent_stack = []

        self.default_style = [deepcopy(sk2_doc.config.default_fill),
                              deepcopy(sk2_doc.config.default_stroke),
                              deepcopy(sk2_doc.config.default_text_style), []]

        cdr_doc.model.translate(self)

        sk2_doc.model.do_update()

    def set_doc_properties(self, obj):
        self.methods.set_default_page_size(obj.page_width, obj.page_height)

    def add_fill_prop(self, obj):
        if obj.fill_color:
            self.fill_props[obj.fill_id] = [FILL_EVENODD, FILL_SOLID,
                                            obj.fill_color]
        else:
            self.fill_props[obj.fill_id] = []

    def get_fill_prop(self, lid):
        res = []
        if lid in self.fill_props:
            res = deepcopy(self.fill_props[lid])
        return res

    def add_stroke_prop(self, obj):
        if obj.stroke_spec & 0x01:
            self.stroke_props[obj.stroke_id] = []
            return
        else:
            color = obj.stroke_color

        if not obj.stroke_color:
            self.stroke_props[obj.stroke_id] = []
            return

        if obj.stroke_spec & 0x04:
            dashes = obj.stroke_dashes
        else:
            dashes = []

        if obj.stroke_spec & 0x02:
            scalable_flag = 1
        else:
            scalable_flag = 0

        self.stroke_props[obj.stroke_id] = [
            STROKE_MIDDLE,
            obj.stroke_width,
            color,
            dashes,
            obj.stroke_caps + 1,
            obj.stroke_join,
            self.pdxf_doc.config.default_stroke_miter_limit,
            self.pdxf_doc.config.default_stroke_behind_flag,
            scalable_flag,
            self.pdxf_doc.config.default_stroke_markers
        ]

    def get_stroke_prop(self, lid):
        res = []
        if lid in self.stroke_props:
            res = deepcopy(self.stroke_props[lid])
        return res

    def add_font_prop(self, obj):
        self.font_props[obj.font_id] = obj.font_name

    def get_font_prop(self, lid):
        res = ''
        if lid in self.font_props:
            res = deepcopy(self.stroke_props[lid])
        return res

    def start_page(self, obj):
        if not self.page_counter:
            self.page_counter += 1
            return False
        page = self.methods.insert_page()
        self.parent_stack.append(page)
        return True

    def close_page(self):
        self.parent_stack = self.parent_stack[:-1]

    def start_layer(self, obj):
        page = self.parent_stack[-1]
        layer_name = ''
        if obj.layer_name: layer_name = str(obj.layer_name)
        layer = self.methods.add_layer(page, layer_name)
        self.parent_stack.append(layer)

    def close_layer(self):
        self.parent_stack = self.parent_stack[:-1]

    def start_group(self):
        parent = self.parent_stack[-1]
        config = self.pdxf_doc.config
        group = sk2_model.Group(config, parent)
        self.methods.append_object(group, parent)
        self.parent_stack.append(group)

    def close_group(self):
        group = self.parent_stack[-1]
        self.parent_stack = self.parent_stack[:-1]
        if not group.childs:
            self.methods.delete_object(group)

    def get_style(self, obj):
        fill_id, outl_id = obj.fill_id, obj.outl_id
        if obj.style_id is not None and self.style_table:
            style_fill, style_outl = self.style_table.get_style(obj.style_id)
            if fill_id is None:
                fill_id = style_fill
            if outl_id is None:
                outl_id = style_outl
        if obj.style_id is not None and fill_id is None and outl_id is None:
            return [[], deepcopy(self.pdxf_doc.config.default_stroke), [], []]
        return [self.get_fill_prop(fill_id), self.get_stroke_prop(outl_id),
                [], []]

    def create_curve(self, obj):
        config = self.pdxf_doc.config
        parent = self.parent_stack[-1]
        paths = deepcopy(obj.paths)
        trafo = deepcopy(obj.trafo)
        style = self.get_style(obj)
        curve = sk2_model.Curve(config, parent, paths, trafo, style)
        self.methods.append_object(curve, parent)

    def create_rectangle(self, obj):
        config = self.pdxf_doc.config
        parent = self.parent_stack[-1]

        w, h = obj.rect_size
        x = y = 0.0
        if w < 0: x = w;w = -w
        if h < 0: y = h;h = -h
        mr = min(w, h) / 2.0
        r1, r2, r3, r4 = obj.radiuses
        radiuses = [r1 / mr, r2 / mr, r3 / mr, r4 / mr]

        trafo = deepcopy(obj.trafo)
        style = self.get_style(obj)

        rect = sk2_model.Rectangle(config, parent, [x, y, w, h], trafo, style,
                                   radiuses)
        self.methods.append_object(rect, parent)

    def create_ellipse(self, obj):
        parent = self.parent_stack[-1]
        w, h = obj.ellipse_size
        rect = [min(w, 0.0), min(h, 0.0), abs(w), abs(h)]
        start, end, pie = obj.ellipse_angles
        circle_type = sk2const.ARC_CHORD
        if start != end:
            circle_type = sk2const.ARC_PIE_SLICE if pie else sk2const.ARC_ARC
        ellipse = sk2_model.Circle(self.pdxf_doc.config, parent, rect,
                                   start, end, circle_type,
                                   self.get_style(obj))
        ellipse.trafo = libgeom.multiply_trafo(ellipse.trafo, obj.trafo)
        self.methods.append_object(ellipse, parent)

    def create_polygon(self, obj):
        self.skip('polygon')

    def add_bitmap(self, obj):
        self.bitmaps[obj.image_id] = obj.bitmaps

    def create_image(self, obj):
        images = [self.get_image(item)
                  for item in self.bitmaps.get(obj.image_id, [])[:2]]
        if not images or images[0] is None or images[0].mode != 'RGB':
            self.skip('image')
            return
        alpha = images[1] if len(images) > 1 else None
        if alpha is not None and \
                (alpha.mode != 'L' or alpha.size != images[0].size):
            alpha = None

        parent = self.parent_stack[-1]
        x0, y0, x1, y1 = obj.image_points
        w, h = images[0].size
        trafo = [abs(x1 - x0) / w, 0.0, 0.0, abs(y1 - y0) / h,
                 min(x0, x1), min(y0, y1)]
        pixmap = sk2_model.Pixmap(self.pdxf_doc.config, parent)
        pixmap.handler.load_from_images(self.pdxf_doc.cms, images[0], alpha)
        pixmap.trafo = libgeom.multiply_trafo(trafo, obj.trafo)
        self.methods.append_object(pixmap, parent)

    def get_image(self, data):
        """
        Bitmap record has BMP like structure: rows go from bottom to top
        """
        start = dword2py_int(data[10:14])
        w, h, _planes, bpp, stride = [dword2py_int(data[i:i + 4])
                                      for i in range(22, 42, 4)]
        mode, raw = {24: ('RGB', 'BGR'), 8: ('L', 'L')}.get(bpp, (None, None))
        if not mode or not w or not h or stride < w * bpp // 8 or \
                len(data) - start < stride * h:
            return None
        return Image.frombytes(mode, (w, h), data[start:start + stride * h],
                               'raw', raw, stride, -1)

    def create_text(self, obj):
        self.skip('text')

    def skip(self, name):
        LOG.warning('CDR %s is not supported, the object is skipped', name)
