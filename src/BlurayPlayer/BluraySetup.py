from Components.ActionMap import HelpableActionMap
from Components.config import config
from Screens.Setup import Setup

from . import PluginLanguageDomain, _
from .BlurayHelper import blurayHelper


class BluraySetup(Setup):
	def __init__(self, session):
		self.hasAacs = blurayHelper.hasBlurayService  # Used in setup.xml.
		Setup.__init__(self, session, "BlurayPlayer", "Extensions/BlurayPlayer", PluginLanguageDomain)
		self["infoActions"] = HelpableActionMap(self, ["InfoActions"], {
			"info": (self.keyInfo, _("About Blu-ray player"))
		}, prio=-1, description=_("Settings"))

	def keyInfo(self):
		from .BlurayAbout import BlurayAbout  # Only needed with the info key.
		self.session.open(BlurayAbout)

	def getCurrentDescription(self):
		description = Setup.getCurrentDescription(self)
		current = self["config"].getCurrent()
		if current and current[1] == config.plugins.blurayplayer.enable_aacs:
			keyDb = blurayHelper.findKeyDb()
			status = _("AACS key database found: %s") % keyDb if keyDb else _("Copy your legally obtained KEYDB.cfg to: %s") % blurayHelper.AACS_KEYDB_PATHS[0]
			description = f"{description}\n{status}"
		return description
