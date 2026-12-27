# -*- coding: utf-8 -*-
#
#  Copyright (C) 2011-2012 by Ihor E. Novikov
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

import zipfile
import zlib

from uc2 import uc2const
from uc2.formats.cdr import cdr_const
from uc2.formats.cdr.cdr_presenter import CDR_Presenter
from uc2.formats.cmx.cmx_presenter import CMX_Presenter
from uc2.formats.sk2.sk2_presenter import SK2_Presenter
from uc2.utils.fsutils import get_fileptr
from uc2.utils.mixutils import merge_cnf


def cdr_loader(appdata, filename=None, fileptr=None, translate=True, cnf=None,
               **kw):
    cnf = merge_cnf(cnf, kw)
    doc = CDR_Presenter(appdata, cnf)
    doc.load(filename)
    if translate:
        sk2_doc = SK2_Presenter(appdata, cnf)
        sk2_doc.doc_file = filename
        doc.traslate_to_sk2(sk2_doc)
        doc.close()
        doc = sk2_doc
    return doc


def cdr_saver(sk2_doc, filename=None, fileptr=None,
              translate=True, cnf=None, **kw):
    kw['pack'] = True
    cnf = merge_cnf(cnf, kw)
    if sk2_doc.cid == uc2const.CMX:
        translate = False
    if translate:
        cnf['v1'] = True
        cnf['v16bit'] = True
        cmx_doc = CMX_Presenter(sk2_doc.appdata, cnf)
        cmx_doc.translate_from_sk2(sk2_doc)
        cmx_doc.save(filename, fileptr)
        cmx_doc.close()
    else:
        sk2_doc.save(filename, fileptr)


def is_zipped_cdr(fileptr):
    try:
        with zipfile.ZipFile(fileptr) as archive:
            names = archive.namelist()
            for name in (cdr_const.ZIP_RIFF_DATA, cdr_const.ZIP_ROOT):
                if name in names:
                    with archive.open(name) as riff:
                        header = riff.read(12)
                    return header[:4] == cdr_const.RIFF_ID and \
                        header[8:] in cdr_const.CDR_ZIP_VERSIONS
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError,
            NotImplementedError):
        pass
    return False


def check_cdr(path):
    fileptr = get_fileptr(path)
    with fileptr:
        header = fileptr.read(12)
        if header[:4] == cdr_const.ZIP_ID:
            return is_zipped_cdr(fileptr)
    if not header[:4] == cdr_const.RIFF_ID:
        return False
    if header[8:] in cdr_const.CDR_VERSIONS:
        return True
    else:
        return False
