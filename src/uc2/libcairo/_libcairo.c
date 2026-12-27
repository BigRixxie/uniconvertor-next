/* _cairo - small module which provides extended binding to Cairo library.
 *
 * Copyright (C) 2011 by Ihor E.Novikov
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

#include <Python.h>
#include <py3cairo.h>

static PyObject *
cairo_DrawRectangle (PyObject *self, PyObject *args) {

	double x, y, w, h;
	PycairoContext *context;
	cairo_t *ctx;

	if (!PyArg_ParseTuple(args, "O!dddd", &PycairoContext_Type, &context, &x, &y, &w, &h)) {
		return NULL;
	}

	ctx = context -> ctx;
	cairo_rectangle(ctx, x, y, w, h);

	Py_RETURN_NONE;
}

static PyObject *
cairo_GetSurfaceFirstPixel (PyObject *self, PyObject *args) {

	PycairoSurface *pysurface;
	cairo_surface_t *surface;
	unsigned char* src;

	if (!PyArg_ParseTuple(args, "O!", &PycairoSurface_Type, &pysurface)) {
		return NULL;
	}

	surface = pysurface ->surface;
	cairo_surface_flush(surface);
	src = cairo_image_surface_get_data(surface);
	if (src == NULL) {
		PyErr_SetString(PyExc_ValueError, "image surface is expected");
		return NULL;
	}
	return Py_BuildValue("[iii]", src[0], src[1], src[2]);
}

static PyObject *
cairo_ApplyTrafoToPath (PyObject *self, PyObject *args) {

	double m11, m12, m21, m22, dx, dy, x, y;
    int i;
	PycairoPath *pypath;
    cairo_path_t *path;
    cairo_path_data_t *data;

	if (!PyArg_ParseTuple(args, "O!dddddd",
			&PycairoPath_Type, &pypath, &m11, &m21, &m12, &m22, &dx, &dy)) {
		return NULL;
	}

    path = pypath ->path;

    for (i=0; i < path->num_data; i += path->data[i].header.length) {
        data = &path->data[i];
		switch (data->header.type) {
			case CAIRO_PATH_MOVE_TO:
				x = data[1].point.x;
				y = data[1].point.y;
				data[1].point.x = m11 * x + m12 * y + dx;
				data[1].point.y = m21 * x + m22 * y + dy;
				break;
			case CAIRO_PATH_LINE_TO:
				x = data[1].point.x;
				y = data[1].point.y;
				data[1].point.x = m11 * x + m12 * y + dx;
				data[1].point.y = m21 * x + m22 * y + dy;
				break;
			case CAIRO_PATH_CURVE_TO:
				x = data[1].point.x;
				y = data[1].point.y;
				data[1].point.x = m11 * x + m12 * y + dx;
				data[1].point.y = m21 * x + m22 * y + dy;

				x = data[2].point.x;
				y = data[2].point.y;
				data[2].point.x = m11 * x + m12 * y + dx;
				data[2].point.y = m21 * x + m22 * y + dy;

				x = data[3].point.x;
				y = data[3].point.y;
				data[3].point.x = m11 * x + m12 * y + dx;
				data[3].point.y = m21 * x + m22 * y + dy;
				break;
			case CAIRO_PATH_CLOSE_PATH:
				break;
        }
    }

	Py_RETURN_NONE;
}


/* Appends item to list and drops the reference; returns -1 on failure */
static int
append_steal(PyObject *list, PyObject *item) {
	int ret;

	if (item == NULL) {
		return -1;
	}
	ret = PyList_Append(list, item);
	Py_DECREF(item);
	return ret;
}

/* Result: [[start_point, [point, ...], is_closed], ...] */
static PyObject *
cairo_GetPDPathFromPath (PyObject *self, PyObject *args) {

	int i, err = 0;
	PycairoPath *pypath;
	cairo_path_t *path;
	cairo_path_data_t *data;
	PyObject *pd_paths, *pd_path = NULL;
	PyObject *pd_points = NULL; /* borrowed from pd_path */

	if (!PyArg_ParseTuple(args, "O!", &PycairoPath_Type, &pypath)) {
		return NULL;
	}

	path = pypath->path;
	pd_paths = PyList_New(0);
	if (pd_paths == NULL) {
		return NULL;
	}

	for (i = 0; i < path->num_data && !err; i += path->data[i].header.length) {
		data = &path->data[i];
		if (data->header.type != CAIRO_PATH_MOVE_TO && pd_path == NULL) {
			continue;
		}
		switch (data->header.type) {
			case CAIRO_PATH_MOVE_TO:
				pd_path = Py_BuildValue("[[dd][]i]",
					data[1].point.x, data[1].point.y, 0);
				err = append_steal(pd_paths, pd_path);
				if (!err) {
					pd_points = PyList_GET_ITEM(pd_path, 1);
				}
				break;
			case CAIRO_PATH_LINE_TO:
				err = append_steal(pd_points, Py_BuildValue("[dd]",
					data[1].point.x, data[1].point.y));
				break;
			case CAIRO_PATH_CURVE_TO:
				err = append_steal(pd_points, Py_BuildValue("[[dd][dd][dd]i]",
					data[1].point.x, data[1].point.y,
					data[2].point.x, data[2].point.y,
					data[3].point.x, data[3].point.y, 0));
				break;
			case CAIRO_PATH_CLOSE_PATH:
				err = PyList_SetItem(pd_path, 2, PyLong_FromLong(1L));
				break;
		}
	}

	if (err) {
		Py_DECREF(pd_paths);
		return NULL;
	}
	return pd_paths;
}

static PyObject *
cairo_ConvertMatrixToTrafo (PyObject *self, PyObject *args) {

	double m11, m12, m21, m22, dx, dy;
	PycairoMatrix *py_matrix;
	cairo_matrix_t *matrix;

	if (!PyArg_ParseTuple(args, "O!", &PycairoMatrix_Type, &py_matrix)) {
		return NULL;
	}

	matrix = &(py_matrix -> matrix);
	m11 = matrix -> xx;
	m21 = matrix -> yx;
	m12 = matrix -> xy;
	m22 = matrix -> yy;
	dx = matrix -> x0;
	dy = matrix -> y0;

	return Py_BuildValue("[dddddd]", m11, m21, m12, m22, dx, dy);
}

static
PyMethodDef cairo_methods[] = {
	{"get_path_from_cpath", cairo_GetPDPathFromPath, METH_VARARGS, NULL},
	{"draw_rect", cairo_DrawRectangle, METH_VARARGS, NULL},
	{"get_trafo", cairo_ConvertMatrixToTrafo, METH_VARARGS, NULL},
	{"apply_trafo", cairo_ApplyTrafoToPath, METH_VARARGS, NULL},
	{"get_pixel", cairo_GetSurfaceFirstPixel, METH_VARARGS, NULL},
	{NULL, NULL, 0, NULL}
};

static struct PyModuleDef _libcairo_module = {
	PyModuleDef_HEAD_INIT, "_libcairo", NULL, -1, cairo_methods
};

PyMODINIT_FUNC
PyInit__libcairo(void)
{
	if (import_cairo() < 0) {
		return NULL;
	}
	return PyModule_Create(&_libcairo_module);
}
