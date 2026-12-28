/*
 * This file code is based on code examples in libbluray library
 * Copyright (C) 2016 Taapat
 *
 * This library is free software; you can redistribute it and/or
 * modify it under the terms of the GNU Lesser General Public
 * License as published by the Free Software Foundation; either
 * version 2.1 of the License, or (at your option) any later version.
 *
 * This library is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
 * Lesser General Public License for more details.
 *
 * You should have received a copy of the GNU Lesser General Public
 * License along with this library. If not, see
 * <http://www.gnu.org/licenses/>.
 */

#include <Python.h>
#include <dirent.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include <libbluray/bluray.h>
#include <udfread/udfread.h>

#define MAX_TITLE_ENTRIES 100

typedef struct {
	uint64_t duration;
	char *clip_id;
	char *languages;
	char *coding_type;
	uint32_t chapters;
	int title_id;
	uint32_t playlist;
} titlelist;

typedef struct {
	int value;
	const char *str;
} VALUE_MAP;

/* Codec map see in enigma pmtparse and servicedvb */
const VALUE_MAP codec_map[] = {
	{0x01, "MPEG-1 Video"},
	{0x02, "MPEG-2 Video"},
	{0x03, "MPEG"},
	{0x04, "MPEG"},
	{0x80, "LPCM"},
	{0x81, "AC3"},
	{0x82, "DTS"},
	{0x83, "TrueHD"},
	{0x84, "AC3+"},
	{0x85, "DTS-HD"},
	{0x86, "DTS-HD"},
	{0xa1, "AC3"},
	{0xa2, "DTS"},
	{0xea, "MPEG"},
	{0x1b, "???"},
	{0x90, "Presentation Graphics"},
	{0x91, "Interactive Graphics"},
	{0x92, "Text Subtitle"},
	{0, NULL}
};

static const char *_lookup_str(const VALUE_MAP *map, int val)
{
	int ii;

	for (ii = 0; map[ii].str; ii++)
		if (val == map[ii].value)
			return map[ii].str;

	return "???";
}

static int appendInfoString(char **text, const char *value, size_t valueLength)
{
	size_t length = *text ? strlen(*text) : 0;
	if (valueLength > SIZE_MAX - length - 2) {
		PyErr_SetString(PyExc_OverflowError, "Blu-ray metadata is too large");
		return 0;
	}
	char *result = realloc(*text, length + valueLength + 2);
	if (!result) {
		PyErr_NoMemory();
		return 0;
	}
	result[length] = '/';
	memcpy(result + length + 1, value, valueLength);
	result[length + valueLength + 1] = '\0';
	*text = result;
	return 1;
}

static int storeInfo(BLURAY_TITLE_INFO* ti, titlelist *tList, int pos)
{
	uint32_t ii;
	if (!ti || !ti->clip_count || !ti->clips)
		return 0;
	BLURAY_CLIP_INFO *ci = &ti->clips[0];
	if (ci->audio_stream_count && !ci->audio_streams)
		return 0;

	tList[pos].duration = ti->duration;
	tList[pos].chapters = ti->chapter_count;
	tList[pos].playlist = ti->playlist;

	for (ii = 0; ii < ti->clip_count; ii++) {
		const char *clip = ti->clips[ii].clip_id;
		if (!appendInfoString(&tList[pos].clip_id, clip, strnlen(clip, sizeof(ti->clips[ii].clip_id))))
			return 0;
	}

	for (ii = 0; ii < ci->audio_stream_count; ii++) {
		const char *lang = (const char *)ci->audio_streams[ii].lang;
		const char *coding = _lookup_str(codec_map, ci->audio_streams[ii].coding_type);
		if (!appendInfoString(&tList[pos].languages, lang, strnlen(lang, sizeof(ci->audio_streams[ii].lang))) ||
				!appendInfoString(&tList[pos].coding_type, coding, strlen(coding)))
			return 0;
	}

	return 1;
}

static void applyPlayerSettings(BLURAY *bd, const char *menu_lang,
		const char *audio_lang, const char *country, int region)
{
	if (menu_lang && *menu_lang) {
		bd_set_player_setting_str(bd, BLURAY_PLAYER_SETTING_MENU_LANG, menu_lang);
		bd_set_player_setting_str(bd, BLURAY_PLAYER_SETTING_PG_LANG, menu_lang);
	}
	if (audio_lang && *audio_lang)
		bd_set_player_setting_str(bd, BLURAY_PLAYER_SETTING_AUDIO_LANG, audio_lang);
	if (country && *country)
		bd_set_player_setting_str(bd, BLURAY_PLAYER_SETTING_COUNTRY_CODE, country);
	if (region == 1 || region == 2 || region == 4)
		bd_set_player_setting(bd, BLURAY_PLAYER_SETTING_REGION_CODE, region);
}

static int parseInfo(const char *bd_path, const char *keyfile, titlelist *tList,
		const char *menu_lang, const char *audio_lang, const char *country, int region)
{
	int ii, pos = 0, ret = 0;

	BLURAY *bd = bd_open(bd_path, keyfile);
	if (!bd) {
		fprintf(stderr, "[blurayinfo] Failed to open:%s\n", bd_path);
		return ret;
	}
	applyPlayerSettings(bd, menu_lang, audio_lang, country, region);

	int title_count = bd_get_titles(bd, TITLES_RELEVANT, 180);
	if (title_count == 0) {
		fprintf(stderr, "[blurayinfo] No usable playlists found!\n");
		goto fail;
	}
	int main_title = bd_get_main_title(bd);
	if (main_title >= 0 && main_title < title_count) {
		BLURAY_TITLE_INFO *ti = bd_get_title_info(bd, main_title, 0);
		tList[pos].title_id = main_title;
		int stored = storeInfo(ti, tList, pos);
		if (ti)
			bd_free_title_info(ti);
		if (!stored)
			goto fail;
		pos++;
	}

	for (ii = 0; ii < title_count && pos < MAX_TITLE_ENTRIES; ii++) {
		if (ii == main_title)
			continue;
		BLURAY_TITLE_INFO *ti = bd_get_title_info(bd, ii, 0);
		tList[pos].title_id = ii;
		int stored = storeInfo(ti, tList, pos);
		if (ti)
			bd_free_title_info(ti);
		if (!stored)
			goto fail;
		pos++;
	}

	ret = 1;
fail:
	bd_close(bd);
	return ret;
}

titlelist *newTitleList(void)
{
	titlelist *tList = calloc(MAX_TITLE_ENTRIES, sizeof(titlelist));
	if (!tList)
		PyErr_NoMemory();
	return tList;
}

void freeTitleList(titlelist *tList)
{
	if (tList) {
		for (int i = 0; i < MAX_TITLE_ENTRIES; i++) {
			free(tList[i].clip_id);
			free(tList[i].languages);
			free(tList[i].coding_type);
		}
	}
	free(tList);
}

PyObject *_getTitles(PyObject *self, PyObject *args)
{
	titlelist *tList;
	int i;
	char *s, *keyfile = NULL, *menu_lang = NULL, *audio_lang = NULL, *country = NULL;
	int region = 0;
	PyObject *plist, *result;

	if(!PyArg_ParseTuple(args, "s|zsssi", &s, &keyfile, &menu_lang,
			&audio_lang, &country, &region)) {
		fprintf(stderr, "[blurayinfo] getTitles: wrong arguments!\n");
		return NULL;
	}

	if(!(result = PyList_New(0)))
		return NULL;

	tList = newTitleList();
	if (!tList) {
		Py_DECREF(result);
		return NULL;
	}
	if(!parseInfo(s, keyfile, tList, menu_lang, audio_lang, country, region)) {
		fprintf(stderr, "[blurayinfo] getTitles: error in parse!\n");
		freeTitleList(tList);
		Py_DECREF(result);
		if (!PyErr_Occurred())
			PyErr_SetString(PyExc_RuntimeError, "Unable to read Blu-ray titles");
		return NULL;
	}

	for (i = 0; i < MAX_TITLE_ENTRIES; i++) {
		if (!tList[i].clip_id)
			break;
		plist = Py_BuildValue("[KsssIiI]", (unsigned long long)tList[i].duration,
			tList[i].clip_id, tList[i].languages ? tList[i].languages : "",
			tList[i].coding_type ? tList[i].coding_type : "",
			(unsigned int)tList[i].chapters, tList[i].title_id, (unsigned int)tList[i].playlist);
		if (!plist || PyList_Append(result, plist) < 0) {
			Py_XDECREF(plist);
			Py_CLEAR(result);
			break;
		}
		Py_DECREF(plist);
	}

	freeTitleList(tList);
	return result;
}

static int parseChapters(const char *bd_path, const char *keyfile, titlelist *tList, int title_id, int clip_id)
{
	int ii, ret = 0, pos = 0;
	uint64_t start_time = 0, end_time = 0;

	BLURAY *bd = bd_open(bd_path, keyfile);
	if (!bd) {
		fprintf(stderr, "[blurayinfo] Failed to open %s\n", bd_path);
		return 0;
	}

	int title_count = bd_get_titles(bd, TITLES_RELEVANT, 180);
	if (title_count == 0 || title_id < 0 || title_id >= title_count) {
		fprintf(stderr, "[blurayinfo] No usable playlists found!\n");
		goto fail;
	}

	BLURAY_TITLE_INFO* ti = bd_get_title_info(bd, title_id, 0);
	if (!ti)
		goto fail;
	if ((ti->chapter_count && !ti->chapters) ||
			(clip_id >= 0 && (!ti->clips || (uint32_t)clip_id >= ti->clip_count))) {
		bd_free_title_info(ti);
		goto fail;
	}
	int chapter_count = ti->chapter_count;
	if (chapter_count >= MAX_TITLE_ENTRIES)
		chapter_count = MAX_TITLE_ENTRIES - 1;

	if (clip_id < 0) {
		for (ii = 0; ii < chapter_count; ii++)
			tList[pos++].duration = ti->chapters[ii].start;
	} else {
		/* Chapters inside of this clip, relative to its start */
		for (ii = 0; ii <= clip_id; ii++) {
			start_time = end_time;
			end_time += ti->clips[ii].out_time - ti->clips[ii].in_time;
		}

		for (ii = 0; ii < chapter_count; ii++) {
			uint64_t chaper_time = ti->chapters[ii].start;
			if (chaper_time > start_time && chaper_time < end_time)
				tList[pos++].duration = chaper_time - start_time;
		}
	}
	tList[pos].duration = UINT64_MAX;
	bd_free_title_info(ti);

	ret = 1;
fail:
	bd_close(bd);
	return ret;
}

PyObject *_getChapters(PyObject *self, PyObject *args)
{
	titlelist *tList;
	int i, c;
	char *s, *keyfile = NULL;
	PyObject *result, *duration;

	if(!PyArg_ParseTuple(args, "sii|z", &s, &i, &c, &keyfile)) {
		fprintf(stderr, "[blurayinfo] getChapters: wrong arguments!\n");
		return NULL;
	}

	if(!(result = PyList_New(0)))
		return NULL;

	tList = newTitleList();
	if (!tList) {
		Py_DECREF(result);
		return NULL;
	}
	if(!parseChapters(s, keyfile, tList, i, c)) {
		fprintf(stderr, "[blurayinfo] getChapters: error in parse!\n");
		freeTitleList(tList);
		Py_DECREF(result);
		PyErr_SetString(PyExc_RuntimeError, "Unable to read Blu-ray chapters");
		return NULL;
	}

	for (i = 0; i < MAX_TITLE_ENTRIES; i++) {
		if (tList[i].duration == UINT64_MAX)
			break;
		duration = PyLong_FromUnsignedLongLong(tList[i].duration);
		if (!duration || PyList_Append(result, duration) < 0) {
			Py_XDECREF(duration);
			Py_CLEAR(result);
			break;
		}
		Py_DECREF(duration);
	}

	freeTitleList(tList);
	return result;
}

static int _lsdir(udfread *udf, const char *path, const char *dirname)
{
	int ret = 0;
	struct udfread_dirent dirent;
	UDFDIR *dir = udfread_opendir(udf, path);

	if (!dir) {
		fprintf(stderr, "[blurayinfo] udfread_opendir(%s) failed!\n", path);
		return 0;
	}

	while (udfread_readdir(dir, &dirent)) {
		if (dirent.d_type == UDF_DT_DIR && !strcmp(dirent.d_name, dirname)) {
			ret = 1;
			break;
		}
	}

	udfread_closedir(dir);
	return ret;
}

static int blurayDir(const char *path)
{
	int ret = 0;
	udfread *udf = udfread_init();

	if (!udf) {
		fprintf(stderr, "[blurayinfo] udfread_init() failed!\n");
		return 0;
	}

	if (udfread_open(udf, path) < 0) {
		fprintf(stderr, "[blurayinfo] udfread_open(%s) failed!\n", path);
		udfread_close(udf);
		return 0;
	}

	if (_lsdir(udf, "/", "BDMV") && _lsdir(udf, "BDMV/", "PLAYLIST"))
		ret = 1;

	udfread_close(udf);
	return ret;
}

PyObject *_isBluray(PyObject *self, PyObject *args)
{
	int ret = 0;
	char *s;

	if(!PyArg_ParseTuple(args, "s", &s)) {
		fprintf(stderr, "[blurayinfo] isBluray: wrong arguments!\n");
		return NULL;
	}

	if (blurayDir(s))
		ret = 1;

	return Py_BuildValue("i", ret);
}

static PyMethodDef blurayinfo_funcs[] = {
	{"getTitles", _getTitles, METH_VARARGS,
		"Return bluray disc title info"},
	{"getChapters", _getChapters, METH_VARARGS,
		"Get chapters from title"},
	{"isBluray", _isBluray, METH_VARARGS,
		"Check if folder structure is as in bluray disc"},
	{NULL, NULL, 0, NULL}
};

#if PY_MAJOR_VERSION >= 3

static struct PyModuleDef moduledef =
{
    PyModuleDef_HEAD_INIT,
    "blurayinfo", "Get info from bluray disc",
    -1,
    blurayinfo_funcs
};

PyMODINIT_FUNC PyInit_blurayinfo(void)
{
    return PyModule_Create(&moduledef);
}

#else

void initblurayinfo(void)
{
	Py_InitModule("blurayinfo", blurayinfo_funcs);
}

#endif
