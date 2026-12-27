/* cms - small module which provides binding to LittleCMS library version 2.
 *
 * Copyright (C) 2011-2012 by Ihor E.Novikov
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
#include <lcms2.h>
#include "../capsule.h"

UC2_CAPSULE(cms_profile, cmsHPROFILE, cmsCloseProfile)
UC2_CAPSULE(cms_transform, cmsHTRANSFORM, cmsDeleteTransform)

static cmsUInt32Number
getLCMStype (const char* mode) {

  if (strcmp(mode, "RGB") == 0) {
    return TYPE_RGBA_8;
  }
  else if (strcmp(mode, "RGBA") == 0) {
    return TYPE_RGBA_8;
  }
  else if (strcmp(mode, "RGBX") == 0) {
    return TYPE_RGBA_8;
  }
  else if (strcmp(mode, "RGBA;16B") == 0) {
    return TYPE_RGBA_16;
  }
  else if (strcmp(mode, "CMYK") == 0) {
    return TYPE_CMYK_8;
  }
  else if (strcmp(mode, "L") == 0) {
    return TYPE_GRAY_8;
  }
  else if (strcmp(mode, "L;16") == 0) {
    return TYPE_GRAY_16;
  }
  else if (strcmp(mode, "L;16B") == 0) {
    return TYPE_GRAY_16_SE;
  }
  else if (strcmp(mode, "YCCA") == 0) {
    return TYPE_YCbCr_8;
  }
  else if (strcmp(mode, "YCC") == 0) {
    return TYPE_YCbCr_8;
  }
  else if (strcmp(mode, "LAB") == 0) {
    return TYPE_Lab_8;
  }

  else {
    return TYPE_GRAY_8;
  }
}


static PyObject *
pycms_OpenProfile(PyObject *self, PyObject *args) {

	char *profile = NULL;
	cmsHPROFILE hProfile;

	if (!PyArg_ParseTuple(args, "s", &profile)){
		return NULL;
	}

	hProfile = cmsOpenProfileFromFile(profile, "r");

	return cms_profile_new(hProfile);
}

static PyObject *
pycms_OpenProfileFromString(PyObject *self, PyObject *args) {

	Py_ssize_t size;
	char *profile;
	cmsHPROFILE hProfile;

	if (!PyArg_ParseTuple(args, "y#", &profile, &size)){
		return NULL;
	}

	hProfile = cmsOpenProfileFromMem(profile, (cmsUInt32Number)size);

	return cms_profile_new(hProfile);
}

static PyObject *
pycms_CreateRGBProfile(PyObject *self, PyObject *args) {

	cmsHPROFILE hProfile;

	hProfile = cmsCreate_sRGBProfile();

	return cms_profile_new(hProfile);
}

static PyObject *
pycms_CreateLabProfile(PyObject *self, PyObject *args) {

	cmsHPROFILE hProfile;

	hProfile = cmsCreateLab4Profile(0);

	return cms_profile_new(hProfile);
}

static PyObject *
pycms_CreateGrayProfile(PyObject *self, PyObject *args) {

	cmsHPROFILE hProfile;
	cmsToneCurve *tonecurve;

	tonecurve = cmsBuildGamma(NULL, 2.2);
	hProfile = cmsCreateGrayProfile(0, tonecurve);
	cmsFreeToneCurve(tonecurve);

	return cms_profile_new(hProfile);
}

static PyObject *
pycms_BuildTransform (PyObject *self, PyObject *args) {

	char *inMode;
	char *outMode;
	int renderingIntent;
	int inFlags;
	cmsUInt32Number flags;
	PyObject *inputProfile;
	PyObject *outputProfile;
	cmsHPROFILE hInputProfile, hOutputProfile;
	cmsHTRANSFORM hTransform;

	if (!PyArg_ParseTuple(args, "OsOsii", &inputProfile, &inMode, &outputProfile, &outMode, &renderingIntent, &inFlags)) {
		return NULL;
	}

	hInputProfile = cms_profile_get(inputProfile);
	if (hInputProfile == NULL) {
		return NULL;
	}
	hOutputProfile = cms_profile_get(outputProfile);
	if (hOutputProfile == NULL) {
		return NULL;
	}
	flags = (cmsUInt32Number) inFlags;

	hTransform = cmsCreateTransform(hInputProfile, getLCMStype(inMode),
			hOutputProfile, getLCMStype(outMode), renderingIntent, flags);

	return cms_transform_new(hTransform);
}

static PyObject *
pycms_BuildProofingTransform (PyObject *self, PyObject *args) {

	char *inMode;
	char *outMode;
	int renderingIntent;
	int proofingIntent;
	int inFlags;
	cmsUInt32Number flags;
	PyObject *inputProfile;
	PyObject *outputProfile;
	PyObject *proofingProfile;

	cmsHPROFILE hInputProfile, hOutputProfile, hProofingProfile;
	cmsHTRANSFORM hTransform;

	if (!PyArg_ParseTuple(args, "OsOsOiii", &inputProfile, &inMode, &outputProfile, &outMode,
			&proofingProfile, &renderingIntent, &proofingIntent, &inFlags)) {
		return NULL;
	}

	hInputProfile = cms_profile_get(inputProfile);
	if (hInputProfile == NULL) {
		return NULL;
	}
	hOutputProfile = cms_profile_get(outputProfile);
	if (hOutputProfile == NULL) {
		return NULL;
	}
	hProofingProfile = cms_profile_get(proofingProfile);
	if (hProofingProfile == NULL) {
		return NULL;
	}
	flags = (cmsUInt32Number) inFlags;

	hTransform = cmsCreateProofingTransform(hInputProfile, getLCMStype(inMode),
			hOutputProfile, getLCMStype(outMode), hProofingProfile, renderingIntent, proofingIntent, flags);

	return cms_transform_new(hTransform);
}

static PyObject *
pycms_SetAlarmCodes (PyObject *self, PyObject *args) {

	int red, green, blue;
	cmsUInt16Number alarm_codes[cmsMAXCHANNELS] = { 0, };

	if (!PyArg_ParseTuple(args, "iii", &red, &green, &blue)) {
		return NULL;
	}

	alarm_codes[0] = (cmsUInt16Number) (red * 256);
	alarm_codes[1] = (cmsUInt16Number) (green * 256);
	alarm_codes[2] = (cmsUInt16Number) (blue * 256);

	cmsSetAlarmCodes(alarm_codes);

	Py_RETURN_NONE;
}

static PyObject *
pycms_TransformPixel (PyObject *self, PyObject *args) {

	unsigned char inbuf[4];
	int channel1,channel2,channel3,channel4;
	PyObject *transform;
	cmsHTRANSFORM hTransform;
	PyObject *result;

	if (!PyArg_ParseTuple(args, "Oiiii", &transform, &channel1, &channel2, &channel3, &channel4)) {
		return NULL;
	}

	inbuf[0]=(unsigned char)channel1;
	inbuf[1]=(unsigned char)channel2;
	inbuf[2]=(unsigned char)channel3;
	inbuf[3]=(unsigned char)channel4;

	hTransform = cms_transform_get(transform);
	if (hTransform == NULL) {
		return NULL;
	}

	cmsDoTransform(hTransform, inbuf, inbuf, 1);

	result = Py_BuildValue("[iiii]", inbuf[0], inbuf[1], inbuf[2], inbuf[3]);
	return result;
}


static PyObject *
pycms_TransformPixel2 (PyObject *self, PyObject *args) {

	double channel1,channel2,channel3,channel4;
	unsigned char inbuf[4];
	PyObject *transform;
	cmsHTRANSFORM hTransform;
	PyObject *result;

	if (!PyArg_ParseTuple(args, "Odddd", &transform, &channel1, &channel2, &channel3, &channel4)) {
		return NULL;
	}

	inbuf[0]=(unsigned char)(channel1*255);
	inbuf[1]=(unsigned char)(channel2*255);
	inbuf[2]=(unsigned char)(channel3*255);
	inbuf[3]=(unsigned char)(channel4*255);

	hTransform = cms_transform_get(transform);
	if (hTransform == NULL) {
		return NULL;
	}

	cmsDoTransform(hTransform, inbuf, inbuf, 1);

	result = Py_BuildValue("(dddd)", (double)inbuf[0]/255, (double)inbuf[1]/255,
			(double)inbuf[2]/255, (double)inbuf[3]/255);

	return result;
}

/* Works on packed pixel buffers instead of the private Pillow structures,
 * so it does not depend on the Pillow version. */
static PyObject *
pycms_TransformBitmap (PyObject *self, PyObject *args) {

	Py_buffer in;
	PyObject *transform;
	PyObject *result = NULL;
	cmsHTRANSFORM hTransform;
	Py_ssize_t pixels, in_size, out_size;

	if (!PyArg_ParseTuple(args, "Oy*n", &transform, &in, &pixels)) {
		return NULL;
	}

	hTransform = cms_transform_get(transform);
	if (hTransform == NULL) {
		goto done;
	}

	in_size = T_CHANNELS(cmsGetTransformInputFormat(hTransform))
		+ T_EXTRA(cmsGetTransformInputFormat(hTransform));
	out_size = T_CHANNELS(cmsGetTransformOutputFormat(hTransform))
		+ T_EXTRA(cmsGetTransformOutputFormat(hTransform));

	if (pixels < 0 || pixels > PY_SSIZE_T_MAX / 8 || pixels > 0xffffffffL
			|| in.len != pixels * in_size) {
		PyErr_SetString(PyExc_ValueError,
			"pixel buffer does not match the transform input format");
		goto done;
	}

	result = PyBytes_FromStringAndSize(NULL, pixels * out_size);
	if (result != NULL) {
		/* lcms leaves the extra channel untouched */
		memset(PyBytes_AS_STRING(result), 0xff, pixels * out_size);
		cmsDoTransform(hTransform, in.buf, PyBytes_AS_STRING(result),
			(cmsUInt32Number)pixels);
	}

done:
	PyBuffer_Release(&in);
	return result;
}

#define BUFFER_SIZE 1000

static PyObject *
pycms_GetProfileName (PyObject *self, PyObject *args) {

	PyObject *profile;
	cmsHPROFILE hProfile;
	char buffer[BUFFER_SIZE] = "";

	if (!PyArg_ParseTuple(args, "O", &profile)) {
		return NULL;
	}

	hProfile = cms_profile_get(profile);
	if (hProfile == NULL) {
		return NULL;
	}

	cmsGetProfileInfoASCII(hProfile,
			cmsInfoDescription,
			cmsNoLanguage, cmsNoCountry,
			buffer, BUFFER_SIZE);

	return PyUnicode_DecodeLatin1(buffer, (Py_ssize_t)strlen(buffer), NULL);
}

static PyObject *
pycms_GetProfileInfo (PyObject *self, PyObject *args) {

	PyObject *profile;
	cmsHPROFILE hProfile;
	char buffer[BUFFER_SIZE] = "";

	if (!PyArg_ParseTuple(args, "O", &profile)) {
		return NULL;
	}

	hProfile = cms_profile_get(profile);
	if (hProfile == NULL) {
		return NULL;
	}

	cmsGetProfileInfoASCII(hProfile,
			cmsInfoModel,
			cmsNoLanguage, cmsNoCountry,
			buffer, BUFFER_SIZE);

	return PyUnicode_DecodeLatin1(buffer, (Py_ssize_t)strlen(buffer), NULL);
}

static PyObject *
pycms_GetProfileInfoCopyright (PyObject *self, PyObject *args) {

	PyObject *profile;
	cmsHPROFILE hProfile;
	char buffer[BUFFER_SIZE] = "";

	if (!PyArg_ParseTuple(args, "O", &profile)) {
		return NULL;
	}

	hProfile = cms_profile_get(profile);
	if (hProfile == NULL) {
		return NULL;
	}

	cmsGetProfileInfoASCII(hProfile,
			cmsInfoCopyright,
			cmsNoLanguage, cmsNoCountry,
			buffer, BUFFER_SIZE);

	return PyUnicode_DecodeLatin1(buffer, (Py_ssize_t)strlen(buffer), NULL);
}

static PyObject *
pycms_GetVersion (PyObject *self, PyObject *args) {
	return Py_BuildValue("i",  LCMS_VERSION);
}

static
PyMethodDef pycms_methods[] = {
	{"getVersion", pycms_GetVersion, METH_VARARGS, NULL},
	{"openProfile", pycms_OpenProfile, METH_VARARGS, NULL},
	{"openProfileFromString", pycms_OpenProfileFromString, METH_VARARGS, NULL},
	{"createRGBProfile", pycms_CreateRGBProfile, METH_VARARGS, NULL},
	{"createLabProfile", pycms_CreateLabProfile, METH_VARARGS, NULL},
	{"createGrayProfile", pycms_CreateGrayProfile, METH_VARARGS, NULL},
	{"buildTransform", pycms_BuildTransform, METH_VARARGS, NULL},
	{"buildProofingTransform", pycms_BuildProofingTransform, METH_VARARGS, NULL},
	{"setAlarmCodes", pycms_SetAlarmCodes, METH_VARARGS, NULL},
	{"transformPixel", pycms_TransformPixel, METH_VARARGS, NULL},
	{"transformPixel2", pycms_TransformPixel2, METH_VARARGS, NULL},
	{"transformBitmap", pycms_TransformBitmap, METH_VARARGS, NULL},
	{"getProfileName", pycms_GetProfileName, METH_VARARGS, NULL},
	{"getProfileInfo", pycms_GetProfileInfo, METH_VARARGS, NULL},
	{"getProfileInfoCopyright", pycms_GetProfileInfoCopyright, METH_VARARGS, NULL},
	{NULL, NULL, 0, NULL}
};

static struct PyModuleDef _cms_module = {
	PyModuleDef_HEAD_INIT, "_cms", NULL, -1, pycms_methods
};

PyMODINIT_FUNC
PyInit__cms(void)
{
	return PyModule_Create(&_cms_module);
}
