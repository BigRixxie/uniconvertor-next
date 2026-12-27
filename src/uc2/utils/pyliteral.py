# -*- coding: utf-8 -*-
#
#  Copyright (C) 2017-2018 by Ihor E. Novikov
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

"""
Reading and writing of Python literals.

sK1 family formats (SK, SK1, SK2, SKP, PDXF) and configs are sequences of
Python calls and assignments. UniConvertor 2.0 simply executed them, so any
document could run any code. Here only calls of the listed methods with
literal arguments are accepted.

UniConvertor 2.0 stored text as Python 2 byte strings: a name is written as
UTF-8 bytes, either raw or as \\x escapes. Both functions keep this notation,
so files are interchangeable with the original application.
"""

import ast
import re

_LONG = re.compile(r"""('(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*")|\b(\d+)[lL]\b""")


def _parse(source, mode='eval'):
    if isinstance(source, str):
        source = source.encode('utf-8', 'surrogateescape')
    # Latin1 maps bytes to the same code points, so after parsing
    # raw bytes and \\x escapes look alike
    source = source.decode('latin1').strip()
    try:
        return ast.parse(source, mode=mode).body
    except SyntaxError:
        # Python 2 long integers: 10L
        fixed = _LONG.sub(lambda m: m.group(1) or m.group(2), source)
        if fixed == source:
            raise
        return ast.parse(fixed, mode=mode).body


def _decode(value, encoding):
    if isinstance(value, str):
        try:
            data = value.encode('latin1')
        except UnicodeEncodeError:  # u'' string
            return value
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            return value
    if isinstance(value, bytes):
        return _decode(value.decode('latin1'), encoding)
    if isinstance(value, (list, tuple)):
        return type(value)(_decode(item, encoding) for item in value)
    if isinstance(value, dict):
        return {_decode(key, encoding): _decode(item, encoding)
                for key, item in value.items()}
    return value


def loads(source, encoding='utf-8'):
    """
    Converts literal source (bytes or str) to Python value
    """
    return _decode(ast.literal_eval(_parse(source)), encoding)


def call(obj, source, methods, encoding='utf-8'):
    """
    Executes line like "name(literal, ...)" as a call of the obj method

    :param obj: object providing methods
    :param source: line (bytes or str)
    :param methods: collection of allowed method names
    :param encoding: encoding of byte strings
    """
    node = _parse(source)
    if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) \
            or node.func.id not in methods:
        raise ValueError('unexpected instruction')
    args = [_decode(ast.literal_eval(arg), encoding) for arg in node.args]
    kwargs = {item.arg: _decode(ast.literal_eval(item.value), encoding)
              for item in node.keywords if item.arg}
    return getattr(obj, node.func.id)(*args, **kwargs)


def public_methods(cls, base):
    """
    Returns names of public methods which are defined in cls but not in base
    """
    return frozenset(name for name, item in vars(cls).items()
                     if callable(item) and not name.startswith('_')
                     and not hasattr(base, name))


def dumps(value):
    """
    Converts Python value to the same literal as Python 2 repr() does
    """
    if isinstance(value, str):
        return repr(value.encode('utf-8', 'surrogateescape'))[1:]
    if isinstance(value, bytes):
        return repr(value)[1:]
    if isinstance(value, list):
        return '[%s]' % ', '.join(dumps(item) for item in value)
    if isinstance(value, tuple):
        tail = ',' if len(value) == 1 else ''
        return '(%s%s)' % (', '.join(dumps(item) for item in value), tail)
    if isinstance(value, dict):
        return '{%s}' % ', '.join('%s: %s' % (dumps(key), dumps(item))
                                  for key, item in value.items())
    return repr(value)
