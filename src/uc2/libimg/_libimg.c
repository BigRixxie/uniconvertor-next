/* libimg - small module which provides binding to ImageMagick.
 *
 * Copyright (C) 2018 by Ihor E.Novikov
 *
 * 	This program is free software: you can redistribute it and/or modify
 *	it under the terms of the GNU Affero General Public License
 *	as published by the Free Software Foundation, either version 3
 *	of the License, or (at your option) any later version.
 *
 *	This program is distributed in the hope that it will be useful,
 *	but WITHOUT ANY WARRANTY; without even the implied warranty of
 *	MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *	GNU General Public License for more details.
 *
 *	You should have received a copy of the GNU Affero General Public License
 *	along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#ifdef UC2_IMAGEMAGICK_6
#include <wand/MagickWand.h>
/* ImageMagick 7 renamed the "Matte" image types */
#define GrayscaleAlphaType GrayscaleMatteType
#define PaletteAlphaType PaletteMatteType
#define TrueColorAlphaType TrueColorMatteType
#define ColorSeparationAlphaType ColorSeparationMatteType
#define PaletteBilevelAlphaType PaletteBilevelMatteType
#else
#include <MagickWand/MagickWand.h>
#endif
#include "../capsule.h"

UC2_CAPSULE(magick_wand, MagickWand *, DestroyMagickWand)

/* Genesis runs once at module import. Terminus is never called: it would
 * invalidate wands which are still referenced from Python. Both functions
 * are kept for API compatibility only. */
static PyObject *
im_NoOp(PyObject *self, PyObject *args) {

	Py_RETURN_NONE;
}

static PyObject *
im_NewImage(PyObject *self, PyObject *args) {

	MagickWand *magick_wand;

	magick_wand = NewMagickWand();

	return magick_wand_new(magick_wand);
}

static PyObject *
im_LoadImage(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	char *filepath = NULL;
	MagickBooleanType status;

	if (!PyArg_ParseTuple(args, "Os", &magick_pointer, &filepath)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	status = MagickReadImage(magick_wand, filepath);

	if (status == MagickFalse){
		return Py_BuildValue("i", 0);
	}

	return Py_BuildValue("i", 1);
}

static PyObject *
im_LoadImageBlob(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	Py_ssize_t size;
	char *blob;
	MagickBooleanType status;

	if (!PyArg_ParseTuple(args, "Oy#", &magick_pointer, &blob, &size)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}

	status = MagickReadImageBlob(magick_wand, blob, (size_t)size);

	if (status == MagickFalse){
		return Py_BuildValue("i", 0);
	}

	return Py_BuildValue("i", 1);
}


static PyObject *
im_MergeLayers(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	MagickResetIterator(magick_wand);

	return magick_wand_new(MagickMergeImageLayers(magick_wand, MergeLayer));
}

static PyObject *
im_WriteImage(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	char *filepath = NULL;
	MagickBooleanType status;

	if (!PyArg_ParseTuple(args, "Os", &magick_pointer, &filepath)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	status = MagickWriteImages(magick_wand, filepath, MagickTrue);

	if (status == MagickFalse){
		return Py_BuildValue("i", 0);
	}

	return Py_BuildValue("i", 1);
}

static PyObject *
im_GetImageBlob(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	unsigned char *blob;
	size_t length;
	PyObject *ret;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	length = 0;
	blob = MagickGetImagesBlob(magick_wand, &length);
	if (blob == NULL) {
		return PyBytes_FromStringAndSize(NULL, 0);
	}
	ret = PyBytes_FromStringAndSize((char *)blob, (Py_ssize_t)length);
	MagickRelinquishMemory(blob);

	return ret;
}

static PyObject *
im_GetNumberImages(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}

	return PyLong_FromSize_t(MagickGetNumberImages(magick_wand));
}

static PyObject *
im_ResetIterator(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	MagickResetIterator(magick_wand);

	Py_RETURN_NONE;
}

static PyObject *
im_NextImage(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	MagickBooleanType status;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	status = MagickNextImage(magick_wand);

	if (status == MagickFalse){
		return Py_BuildValue("i", 0);
	}

	return Py_BuildValue("i", 1);
}


// Image types from MagickCore/image.h
//
//   UndefinedType,
//   BilevelType,
//   GrayscaleType,
//   GrayscaleAlphaType,
//   PaletteType,
//   PaletteAlphaType,
//   TrueColorType,
//   TrueColorAlphaType,
//   ColorSeparationType,
//   ColorSeparationAlphaType,
//   OptimizeType,
//   PaletteBilevelAlphaType

static PyObject *
im_GetImageType(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	ImageType img_type;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	img_type = MagickGetImageType(magick_wand);
	if (img_type == PaletteType) {
		/* new versions report storage type, so gray PNG is a palette */
		ExceptionInfo *exception = AcquireExceptionInfo();
		img_type = IdentifyImageType(GetImageFromMagickWand(magick_wand), exception);
		exception = DestroyExceptionInfo(exception);
	}

	if (img_type == BilevelType){
		return Py_BuildValue("s", "BilevelType");
	}
	else if (img_type == GrayscaleType){
		return Py_BuildValue("s", "GrayscaleType");
	}
	else if (img_type == GrayscaleAlphaType){
		return Py_BuildValue("s", "GrayscaleMatteType");
	}
	else if (img_type == PaletteType){
		return Py_BuildValue("s", "PaletteType");
	}
	else if (img_type == PaletteAlphaType){
		return Py_BuildValue("s", "PaletteMatteType");
	}
	else if (img_type == TrueColorType){
		return Py_BuildValue("s", "TrueColorType");
	}
	else if (img_type == TrueColorAlphaType){
		return Py_BuildValue("s", "TrueColorMatteType");
	}
	else if (img_type == ColorSeparationType){
		return Py_BuildValue("s", "ColorSeparationType");
	}
	else if (img_type == ColorSeparationAlphaType){
		return Py_BuildValue("s", "ColorSeparationMatteType");
	}
	else if (img_type == OptimizeType){
		return Py_BuildValue("s", "OptimizeType");
	}
	else if (img_type == PaletteBilevelAlphaType){
		return Py_BuildValue("s", "PaletteBilevelMatteType");
	}
	else {
		return Py_BuildValue("s", "UndefinedType");
	}
}

// Colorspace types from magick/colorspace.h
//
// UndefinedColorspace
// CMYColorspace
// CMYKColorspace
// GRAYColorspace
// HCLColorspace
// HCLpColorspace
// HSBColorspace
// HSIColorspace
// HSLColorspace
// HSVColorspace
// HWBColorspace
// LabColorspace
// LCHColorspace
// LCHabColorspace
// LCHuvColorspace
// LogColorspace
// LMSColorspace
// LuvColorspace
// OHTAColorspace
// Rec601YCbCrColorspace
// Rec709YCbCrColorspace
// RGBColorspace
// scRGBColorspace
// sRGBColorspace
// TransparentColorspace
// xyYColorspace
// XYZColorspace
// YCbCrColorspace
// YCCColorspace
// YDbDrColorspace
// YIQColorspace
// YPbPrColorspace
// YUVColorspace
// LinearGRAYColorspace

static PyObject *
im_GetColorspace(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	ColorspaceType cs;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	cs = MagickGetImageColorspace(magick_wand);

	if (cs == RGBColorspace){
		return Py_BuildValue("s", "RGBColorspace");
	}
	else if (cs == GRAYColorspace){
		return Py_BuildValue("s", "GRAYColorspace");
	}
	else if (cs == TransparentColorspace){
		return Py_BuildValue("s", "TransparentColorspace");
	}
	else if (cs == OHTAColorspace){
		return Py_BuildValue("s", "OHTAColorspace");
	}
	else if (cs == LabColorspace){
		return Py_BuildValue("s", "LabColorspace");
	}
	else if (cs == XYZColorspace){
		return Py_BuildValue("s", "XYZColorspace");
	}
	else if (cs == YCbCrColorspace){
		return Py_BuildValue("s", "YCbCrColorspace");
	}
	else if (cs == YCCColorspace){
		return Py_BuildValue("s", "YCCColorspace");
	}
	else if (cs == YIQColorspace){
		return Py_BuildValue("s", "YIQColorspace");
	}
	else if (cs == YPbPrColorspace){
		return Py_BuildValue("s", "YPbPrColorspace");
	}
	else if (cs == YUVColorspace){
		return Py_BuildValue("s", "YUVColorspace");
	}
	else if (cs == CMYKColorspace){
		return Py_BuildValue("s", "CMYKColorspace");
	}
	else if (cs == sRGBColorspace){
		return Py_BuildValue("s", "sRGBColorspace");
	}
	else if (cs == HSBColorspace){
		return Py_BuildValue("s", "HSBColorspace");
	}
	else if (cs == HSLColorspace){
		return Py_BuildValue("s", "HSLColorspace");
	}
	else if (cs == HWBColorspace){
		return Py_BuildValue("s", "HWBColorspace");
	}
	else if (cs == Rec601YCbCrColorspace){
		return Py_BuildValue("s", "Rec601YCbCrColorspace");
	}
	else if (cs == Rec709YCbCrColorspace){
		return Py_BuildValue("s", "Rec709YCbCrColorspace");
	}
	else if (cs == LogColorspace){
		return Py_BuildValue("s", "LogColorspace");
	}
	else if (cs == CMYColorspace){
		return Py_BuildValue("s", "CMYColorspace");
	}
	else {
		return Py_BuildValue("s", "UndefinedColorspace");
	}
}

static PyObject *
im_CloneImage(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	MagickWand *wand_clone;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	wand_clone = CloneMagickWand(magick_wand);

	return magick_wand_new(wand_clone);
}

static PyObject *
im_SetImageFormat(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	char *format = NULL;
	MagickBooleanType status;

	if (!PyArg_ParseTuple(args, "Os", &magick_pointer, &format)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	status = MagickSetImageFormat(magick_wand, format);

	if (status == MagickFalse){
		return Py_BuildValue("i", 0);
	}

	return Py_BuildValue("i", 1);
}


static ImageType
get_image_type(char* mode) {

  if (strcmp(mode, "BilevelType") == 0) {
    return BilevelType;
  }
  else if (strcmp(mode, "GrayscaleType") == 0) {
    return GrayscaleType;
  }
  else if (strcmp(mode, "GrayscaleMatteType") == 0) {
    return GrayscaleAlphaType;
  }
  else if (strcmp(mode, "PaletteType") == 0) {
    return PaletteType;
  }
  else if (strcmp(mode, "PaletteMatteType") == 0) {
    return PaletteAlphaType;
  }
  else if (strcmp(mode, "TrueColorType") == 0) {
    return TrueColorType;
  }
  else if (strcmp(mode, "TrueColorMatteType") == 0) {
    return TrueColorAlphaType;
  }
  else if (strcmp(mode, "ColorSeparationType") == 0) {
    return ColorSeparationType;
  }
  else if (strcmp(mode, "ColorSeparationMatteType") == 0) {
    return ColorSeparationAlphaType;
  }
  else {
    return TrueColorType;
  }
}

static PyObject *
im_SetImageType(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;
	char *img_type = NULL;

	if (!PyArg_ParseTuple(args, "Os", &magick_pointer, &img_type)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	MagickSetImageType(magick_wand, get_image_type(img_type));

	Py_RETURN_NONE;
}

static PyObject *
im_RemoveAlpaChannel(PyObject *self, PyObject *args) {

	PyObject *magick_pointer;
	MagickWand *magick_wand;

	if (!PyArg_ParseTuple(args, "O", &magick_pointer)){
		return NULL;
	}

	magick_wand = magick_wand_get(magick_pointer);
	if (magick_wand == NULL) {
		return NULL;
	}
	MagickSetImageAlphaChannel(magick_wand, DeactivateAlphaChannel);

	Py_RETURN_NONE;
}

static PyObject *
im_GetVersion(PyObject *self, PyObject *args) {

	size_t ver;
	PyObject *version_tuple;

	version_tuple = PyTuple_New(2);
	PyTuple_SetItem(version_tuple, 0, Py_BuildValue("s", GetMagickVersion(&ver)));
	PyTuple_SetItem(version_tuple, 1, PyLong_FromSize_t(ver));
	return version_tuple;
}

static
PyMethodDef im_methods[] = {
		{"init_magick", im_NoOp, METH_VARARGS, NULL},
		{"terminate_magick", im_NoOp, METH_VARARGS, NULL},
		{"new_image", im_NewImage, METH_VARARGS, NULL},
		{"load_image", im_LoadImage, METH_VARARGS, NULL},
		{"load_image_blob", im_LoadImageBlob, METH_VARARGS, NULL},
		{"merge_layers", im_MergeLayers, METH_VARARGS, NULL},
		{"write_image", im_WriteImage, METH_VARARGS, NULL},
		{"get_image_blob", im_GetImageBlob, METH_VARARGS, NULL},
		{"get_number_images", im_GetNumberImages, METH_VARARGS, NULL},
		{"reset_iterator", im_ResetIterator, METH_VARARGS, NULL},
		{"next_image", im_NextImage, METH_VARARGS, NULL},
		{"get_image_type", im_GetImageType, METH_VARARGS, NULL},
		{"get_colorspace", im_GetColorspace, METH_VARARGS, NULL},
		{"clone_image", im_CloneImage, METH_VARARGS, NULL},
		{"set_image_format", im_SetImageFormat, METH_VARARGS, NULL},
		{"set_image_type", im_SetImageType, METH_VARARGS, NULL},
		{"remove_alpha_channel", im_RemoveAlpaChannel, METH_VARARGS, NULL},
		{"get_version", im_GetVersion, METH_VARARGS, NULL},

	{NULL, NULL, 0, NULL}
};

static struct PyModuleDef _libimg_module = {
	PyModuleDef_HEAD_INIT, "_libimg", NULL, -1, im_methods
};

PyMODINIT_FUNC
PyInit__libimg(void)
{
	MagickWandGenesis();
	return PyModule_Create(&_libimg_module);
}
