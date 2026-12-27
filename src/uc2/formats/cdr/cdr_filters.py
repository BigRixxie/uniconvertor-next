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

import io
import struct
import zipfile
import zlib

from uc2 import _, events
from uc2.utils import get_chunk_size, dword2py_int, py_int2dword
from uc2.formats.riff import model
from uc2.formats.cdr import cdr_const
from uc2.formats.cdr.cdr_model import generic_dict
from uc2.formats.generic_filters import AbstractLoader, AbstractSaver


class CDR_Loader(AbstractLoader):
    name = 'CDR_Loader'
    version = b'CDRC'
    obj_map = {}

    tr_objs = 0
    num_objs = 0

    file_size = 0
    file_position = 0
    stream_start = 0
    stream_size = 0
    stream_decompr_size = 0
    stream_position = 0

    def do_load(self):
        self.parent_stack = []
        self.streams = []
        header = self.fileptr.read(4)
        self.fileptr.seek(0)
        if header == cdr_const.ZIP_ID:
            fileptr = io.BytesIO(self.unpack())
            self.file_size = len(fileptr.getvalue())
            self.model = self.parse_file(fileptr)
        else:
            self.model = self.parse_file(self.fileptr)

    def unpack(self):
        with zipfile.ZipFile(self.fileptr) as archive:
            def read(name):
                if archive.getinfo(name).file_size > cdr_const.ZIP_MAX_SIZE:
                    raise ValueError('Too large file in CDR archive: ' + name)
                return archive.read(name)

            if cdr_const.ZIP_ROOT not in archive.namelist():
                return read(cdr_const.ZIP_RIFF_DATA)
            names = read(cdr_const.ZIP_FILE_LIST).decode('utf-8').split()
            self.streams = [read(cdr_const.ZIP_DATA_DIR + name)
                            for name in names]
            return read(cdr_const.ZIP_ROOT)

    def resolve_chunk(self, chunk):
        """
        X6 record is a reference: file number, size and offset. The data
        follows the size if there is no file.
        """
        number, size, offset = struct.unpack('<iII', chunk[:12])
        if number < 0:
            return chunk[8:8 + size]
        return self.streams[number][offset:offset + size]

    def report_position(self, position):
        if 100.0 * (position - self.file_position) / self.file_size > 3.0:
            msg = _('Parsing in progress...')
            events.emit(events.FILTER_INFO, msg, position / self.file_size)
        self.file_position = position

    def report_stream_position(self, position):
        position = self.stream_start
        position += self.stream_size * position / self.stream_decompr_size
        self.report_position(position)

    def read_data(self, fileptr, size):
        rest = max(0, self.file_size - fileptr.tell())
        return fileptr.read(max(0, min(size, rest)))

    def parse_file(self, fileptr):
        identifier = fileptr.read(4)
        size_field = fileptr.read(4)
        list_identifier = fileptr.read(4)
        self.version = list_identifier
        self.obj_map = generic_dict
        obj = model.RiffRootList(identifier + size_field + list_identifier)

        size = get_chunk_size(size_field)
        # Size can be wrong if the file is truncated
        while fileptr.tell() < min(size + 8, self.file_size):
            ret = self.parse_stream(fileptr)
            obj.childs.append(ret)

        return obj

    def get_class(self, identifier, list_identifier=''):
        if list_identifier:
            if list_identifier in self.obj_map:
                return self.obj_map[list_identifier]
            else:
                return model.RiffList
        else:
            if identifier in self.obj_map:
                return self.obj_map[identifier]
            else:
                return model.RiffObject

    def parse_stream(self, fileptr):
        identifier = fileptr.read(4)
        if identifier == b'LIST':
            return self.parse_list(fileptr, identifier)
        else:
            return self.parse_object(fileptr, identifier)

    def parse_list(self, fileptr, identifier):
        size_field = fileptr.read(4)
        list_identifier = fileptr.read(4)

        size = get_chunk_size(size_field)
        offset = fileptr.tell()

        if list_identifier == b'cmpr':
            fileptr.seek(offset)
            self.stream_start = offset
            self.stream_size = get_chunk_size(size_field)
            chunk = self.read_data(fileptr, size - 4)
            return self.parse_cmpr_list(identifier + size_field + \
                                        list_identifier + chunk)

        class_ = self.get_class(identifier, list_identifier)
        obj = class_(identifier + size_field + list_identifier)

        while fileptr.tell() <= offset + size - 8:
            ret = self.parse_stream(fileptr)
            if ret is None:
                fileptr.seek(offset)
                chunk = self.read_data(fileptr, size - 4)
                return model.RiffUnparsedList(identifier + size_field + \
                                              list_identifier + chunk)
            else:
                obj.childs.append(ret)

        return obj

    def parse_object(self, fileptr, identifier):
        if not identifier[:3].isalnum():
            return None
        size_field = fileptr.read(4)
        size = get_chunk_size(size_field)
        chunk = self.read_data(fileptr, size)
        self.report_position(fileptr.tell())
        if self.streams:
            chunk = self.resolve_chunk(chunk)
            size_field = py_int2dword(len(chunk))
        class_ = self.get_class(identifier)
        return class_(identifier + size_field + chunk)

    def parse_cmpr_list(self, buff):
        obj = model.RiffCmprList(buff)
        compressedsize = dword2py_int(buff[12:16])

        decomp = zlib.decompressobj()
        uncompresseddata = decomp.decompress(buff[36:],
                                             cdr_const.ZIP_MAX_SIZE)

        blocksizesdata = zlib.decompress(buff[36 + compressedsize:])
        blocksizes = []
        for i in range(0, len(blocksizesdata), 4):
            blocksizes.append(dword2py_int(blocksizesdata[i:i + 4]))

        stream = io.BytesIO(uncompresseddata)
        self.stream_decompr_size = len(uncompresseddata)
        while stream.tell() < len(uncompresseddata):
            ret = self.parse_comressed_stream(stream, blocksizes)
            obj.childs.append(ret)

        return obj

    def parse_comressed_stream(self, stream, blocksizes):
        identifier = stream.read(4)
        if identifier == b'LIST':
            return self.parse_compressed_list(stream, identifier, blocksizes)
        else:
            return self.parse_compressed_object(stream, identifier, blocksizes)

    def parse_compressed_list(self, stream, identifier, blocksizes):
        rawsize = dword2py_int(stream.read(4))
        list_identifier = stream.read(4)
        size = blocksizes[rawsize]

        size_field = py_int2dword(size)
        if size & 1: size += 1

        offset = stream.tell()

        if list_identifier == b'stlt' and \
                self.version in cdr_const.CDR_ZIP_VERSIONS:
            # This list has raw data instead of chunks
            chunk = stream.read(size - 4)
            return self.get_class(list_identifier)(
                list_identifier + size_field + chunk)

        class_ = self.get_class(identifier, list_identifier)
        obj = class_(identifier + size_field + list_identifier)

        while stream.tell() <= offset + size - 8:
            ret = self.parse_comressed_stream(stream, blocksizes)
            if ret is None:
                stream.seek(offset)
                chunk = stream.read(size - 4)
                return model.RiffUnparsedList(identifier + size_field + \
                                              list_identifier + chunk)
            else:
                obj.childs.append(ret)

        return obj

    def parse_compressed_object(self, stream, identifier, blocksizes):
        if not identifier[:3].isalnum():
            return None
        rawsize = dword2py_int(stream.read(4))
        size = blocksizes[rawsize]
        size_field = py_int2dword(size)
        if size & 1: size += 1
        chunk = stream.read(size)
        self.report_stream_position(stream.tell())
        class_ = self.get_class(identifier)
        return class_(identifier + size_field + chunk)


class CDR_Saver(AbstractSaver):
    name = 'CDR_Saver'

    def do_save(self):
        self.fileptr.write(self.model.get_chunk())
