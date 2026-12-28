from os import environ
from gettext import bindtextdomain, dgettext, gettext

from Components.Language import language
from Components.config import ConfigSelection, ConfigSubsection, ConfigYesNo, config
from Tools.Directories import resolveFilename, SCOPE_PLUGINS


__version__ = "1.1"

PluginLanguageDomain = "BlurayPlayer"

AACS_KEYDB_PATHS = (
	'/media/hdd/aacs/KEYDB.cfg',
	'/etc/xdg/aacs/KEYDB.cfg',
)
AACS_DATABASE_URL = 'https://fvonline-db.bplaced.net/'

BLURAY_LANGUAGE_CHOICES = [
	('auto', 'Use Enigma2 language settings'),
	('deu', 'German'),
	('eng', 'English'),
	('fra', 'French'),
	('ita', 'Italian'),
	('nld', 'Dutch'),
	('pol', 'Polish'),
	('por', 'Portuguese'),
	('spa', 'Spanish'),
	('ces', 'Czech'),
	('slk', 'Slovak'),
	('hun', 'Hungarian'),
	('ron', 'Romanian'),
	('rus', 'Russian'),
	('tur', 'Turkish'),
]

ISO639_MAP = {
	'cs': 'ces', 'cz': 'ces', 'de': 'deu', 'en': 'eng', 'es': 'spa',
	'fr': 'fra', 'hu': 'hun', 'it': 'ita', 'nl': 'nld', 'pl': 'pol',
	'pt': 'por', 'ro': 'ron', 'ru': 'rus', 'sk': 'slk', 'tr': 'tur',
}

ISO639_ALIASES = {
	'cze': 'ces', 'dut': 'nld', 'fre': 'fra', 'ger': 'deu',
	'rum': 'ron', 'slo': 'slk',
}


def findAacsKeyDb():
	from os import R_OK, access, path

	for keydb in AACS_KEYDB_PATHS:
		if path.isfile(keydb) and access(keydb, R_OK):
			return keydb
	return None

if not hasattr(config.plugins, 'blurayplayer'):
	config.plugins.blurayplayer = ConfigSubsection()
if not hasattr(config.plugins.blurayplayer, 'enable_aacs'):
	config.plugins.blurayplayer.enable_aacs = ConfigYesNo(default=False)
if not hasattr(config.plugins.blurayplayer, 'disc_language'):
	config.plugins.blurayplayer.disc_language = ConfigSelection(
		default='auto', choices=BLURAY_LANGUAGE_CHOICES)
if not hasattr(config.plugins.blurayplayer, 'audio_language'):
	config.plugins.blurayplayer.audio_language = ConfigSelection(
		default='auto', choices=BLURAY_LANGUAGE_CHOICES)
if not hasattr(config.plugins.blurayplayer, 'region'):
	config.plugins.blurayplayer.region = ConfigSelection(default='auto', choices=[
		('auto', 'Automatic'), ('1', 'Region A'), ('2', 'Region B'), ('4', 'Region C')])


def normalizeLanguage(code):
	code = (code or '').lower()
	return ISO639_ALIASES.get(code, ISO639_MAP.get(code, code))


def getSystemLanguage():
	return normalizeLanguage(language.getLanguage().split('_', 1)[0]) or 'eng'


def getDiscLanguage():
	value = config.plugins.blurayplayer.disc_language.value
	return getSystemLanguage() if value == 'auto' else normalizeLanguage(value)


def getAudioLanguage():
	value = config.plugins.blurayplayer.audio_language.value
	if value != 'auto':
		return normalizeLanguage(value)
	try:
		for value in config.autolanguage.audio_autoselect1.value.split():
			value = normalizeLanguage(value)
			if len(value) == 3:
				return value
	except Exception:
		pass
	return getDiscLanguage()


def getCountryCode():
	parts = language.getLanguage().split('_', 1)
	if len(parts) > 1 and len(parts[1]) >= 2:
		return parts[1][:2].upper()
	return {
		'ces': 'CZ', 'deu': 'DE', 'eng': 'GB', 'fra': 'FR', 'hun': 'HU',
		'ita': 'IT', 'nld': 'NL', 'pol': 'PL', 'por': 'PT', 'ron': 'RO',
		'rus': 'RU', 'slk': 'SK', 'spa': 'ES', 'tur': 'TR',
	}.get(getDiscLanguage(), 'GB')


def getRegionCode():
	value = config.plugins.blurayplayer.region.value
	if value != 'auto':
		return int(value)
	country = getCountryCode()
	if country in ('CA', 'JP', 'KR', 'MX', 'US'):
		return 1
	if country in ('CN', 'IN', 'KZ', 'MN', 'RU'):
		return 4
	return 2


def localeInit():
	environ['LANGUAGE'] = language.getLanguage()[:2]
	bindtextdomain(PluginLanguageDomain, resolveFilename(SCOPE_PLUGINS,
			'Extensions/BlurayPlayer/locale'))


def _(txt):
	t = dgettext(PluginLanguageDomain, txt)
	if t == txt:
		t = gettext(txt)
	return t


localeInit()
language.addCallback(localeInit)
