/* Typed PyCapsule helpers shared by the native extensions
 *
 * Copyright (C) 2013 by Ihor E.Novikov
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Affero General Public License
 * as published by the Free Software Foundation, either version 3
 * of the License, or (at your option) any later version.

 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU Affero General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

#ifndef UC2_CAPSULE_H
#define UC2_CAPSULE_H

#include <Python.h>

/* Defines NAME_new(), NAME_get() and a destructor. NAME_new() maps a NULL
 * pointer to None; NAME_get() returns NULL with an exception set when the
 * object is not a capsule of this very type. */
#define UC2_CAPSULE(NAME, TYPE, FREE)                                      \
    static void NAME##_free(PyObject *capsule) {                           \
        FREE((TYPE)PyCapsule_GetPointer(capsule, "uc2." #NAME));           \
    }                                                                      \
    static PyObject *NAME##_new(TYPE ptr) {                                \
        if (ptr == NULL) Py_RETURN_NONE;                                   \
        return PyCapsule_New((void *)ptr, "uc2." #NAME, NAME##_free);      \
    }                                                                      \
    static inline TYPE NAME##_get(PyObject *capsule) {                            \
        return (TYPE)PyCapsule_GetPointer(capsule, "uc2." #NAME);          \
    }

#endif
