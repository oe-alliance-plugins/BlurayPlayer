from os import R_OK, access
from os.path import isfile

from Components.config import config
from Components.Language import language
from Components.SystemInfo import BoxInfo


class BlurayHelper:
	AACS_KEYDB_PATHS = ("/media/hdd/aacs/KEYDB.cfg", "/etc/xdg/aacs/KEYDB.cfg")
	COUNTRIES = {
		"ces": "CZ", "deu": "DE", "eng": "GB", "fra": "FR", "hun": "HU", "ita": "IT", "nld": "NL", "pol": "PL",
		"por": "PT", "ron": "RO", "rus": "RU", "slk": "SK", "spa": "ES", "tur": "TR"
	}
	LANGUAGES = {
		"cs": "ces", "cz": "ces", "de": "deu", "en": "eng", "es": "spa", "fr": "fra", "hu": "hun", "it": "ita",
		"nl": "nld", "pl": "pol", "pt": "por", "ro": "ron", "ru": "rus", "sk": "slk", "tr": "tur",
		"cze": "ces", "dut": "nld", "fre": "fra", "ger": "deu", "rum": "ron", "slo": "slk"
	}
	REGION_A = ("CA", "JP", "KR", "MX", "US")
	REGION_C = ("CN", "IN", "KZ", "MN", "RU")

	def __init__(self):
		# Only the enigma2 of these images can play bluray:// services, the others get the m2ts files.
		self.hasBlurayService = BoxInfo.getItem("distro") in ("openatv", "openspa")

	def findKeyDb(self):
		return next((x for x in self.AACS_KEYDB_PATHS if isfile(x) and access(x, R_OK)), None)

	def normalizeLanguage(self, code):
		code = (code or "").lower()
		return self.LANGUAGES.get(code, code)

	def getDiscLanguage(self):
		value = config.plugins.blurayplayer.disc_language.value
		return (self.normalizeLanguage(language.getLanguage().split("_", 1)[0]) or "eng") if value == "auto" else value

	def getAudioLanguages(self):  # The preferred languages, the best one first.
		value = config.plugins.blurayplayer.audio_language.value
		languages = [] if value == "auto" else [value]
		for setting in (config.autolanguage.audio_autoselect1, config.autolanguage.audio_autoselect2, config.autolanguage.audio_autoselect3, config.autolanguage.audio_autoselect4):
			for code in [self.normalizeLanguage(x) for x in setting.value.split()]:
				if len(code) == 3 and code not in languages:
					languages.append(code)
		return languages or [self.getDiscLanguage()]

	def getCountry(self):
		parts = language.getLanguage().split("_", 1)
		return parts[1][:2].upper() if len(parts) > 1 and len(parts[1]) > 1 else self.COUNTRIES.get(self.getDiscLanguage(), "GB")

	def getRegion(self):
		value = config.plugins.blurayplayer.region.value
		country = self.getCountry()
		return int(value) if value != "auto" else 1 if country in self.REGION_A else 4 if country in self.REGION_C else 2

	def getTrackLanguages(self, audio, title):  # The language of the disc for every track of the service.
		languages = []
		position = 0
		count = audio.getNumberOfTracks()
		for track in range(count):
			if count == len(title["languages"]):
				found = track
			else:  # The service does not know all tracks of the disc, compare the codecs.
				description = audio.getTrackInfo(track).getDescription()
				found = next((x for x in range(position, len(title["codecs"])) if title["codecs"][x] == description), None)
			languages.append("" if found is None else self.normalizeLanguage(title["languages"][found]))
			position = position if found is None else found + 1
		return languages


blurayHelper = BlurayHelper()
