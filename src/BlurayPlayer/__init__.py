from gettext import bindtextdomain, dgettext, gettext, translation
from os.path import join

from Components.config import ConfigSelection, ConfigSubsection, ConfigYesNo, config
from Components.Language import language
from Tools.Directories import SCOPE_PLUGINS, resolveFilename

__version__ = "1.1"

PluginLanguageDomain = "BlurayPlayer"
IMAGE_EXTENSIONS = (".iso", ".img", ".nrg")
PLUGINPATH = resolveFilename(SCOPE_PLUGINS, f"Extensions/{PluginLanguageDomain}/")


def localeInit():
	bindtextdomain(PluginLanguageDomain, join(PLUGINPATH, "locale"))


def pluginCatalog():
	# The plugin's own catalogue for the current language ({} without one); gettext caches the file.
	return getattr(translation(PluginLanguageDomain, join(PLUGINPATH, "locale"), fallback=True), "_catalog", {})


def _(txt):
	t = dgettext(PluginLanguageDomain, txt)
	if t == txt and txt not in pluginCatalog():
		# Only strings the plugin does not translate fall back to enigma2's catalogue.
		t = gettext(txt)
	return t


localeInit()
language.addCallback(localeInit)

languageChoices = [
	("auto", _("Use Enigma2 language settings")),
	("deu", _("German")),
	("eng", _("English")),
	("fra", _("French")),
	("ita", _("Italian")),
	("nld", _("Dutch")),
	("pol", _("Polish")),
	("por", _("Portuguese")),
	("spa", _("Spanish")),
	("ces", _("Czech")),
	("slk", _("Slovak")),
	("hun", _("Hungarian")),
	("ron", _("Romanian")),
	("rus", _("Russian")),
	("tur", _("Turkish"))
]
config.plugins.blurayplayer = ConfigSubsection()
config.plugins.blurayplayer.enable_aacs = ConfigYesNo(default=False)
config.plugins.blurayplayer.disc_language = ConfigSelection(default="auto", choices=languageChoices)
config.plugins.blurayplayer.audio_language = ConfigSelection(default="auto", choices=languageChoices)
config.plugins.blurayplayer.region = ConfigSelection(default="auto", choices=[
	("auto", _("Automatic")),
	("1", _("Region A")),
	("2", _("Region B")),
	("4", _("Region C"))
])
