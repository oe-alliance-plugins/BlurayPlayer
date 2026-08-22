from os import environ
from gettext import bindtextdomain, dgettext, gettext

from Components.Language import language
from Components.config import ConfigSubsection, ConfigYesNo, config
from Tools.Directories import resolveFilename, SCOPE_PLUGINS


AACS_KEYDB_PATHS = (
	'/media/hdd/aacs/KEYDB.cfg',
	'/etc/xdg/aacs/KEYDB.cfg',
)
AACS_DATABASE_URL = 'https://fvonline-db.bplaced.net/'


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


def localeInit():
	environ['LANGUAGE'] = language.getLanguage()[:2]
	bindtextdomain('BlurayPlayer', resolveFilename(SCOPE_PLUGINS,
			'Extensions/BlurayPlayer/locale'))


def _(txt):
	t = dgettext('BlurayPlayer', txt)
	if t == txt:
		t = gettext(txt)
	return t


localeInit()
language.addCallback(localeInit)
