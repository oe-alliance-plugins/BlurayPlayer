from os.path import isdir, join

from Components.ActionMap import ActionMap
from Components.config import config
from Components.FileList import FileList
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen

from . import _
from .BlurayUi import BlurayMain
from .blurayinfo import isBluray


class BlurayPlayerDirBrowser(Screen):
	def __init__(self, session):
		Screen.__init__(self, session)
		self.skinName = ["BlurayPlayerDirBrowser", "FileBrowser"]
		if hasattr(self, "setImage") and not self.getImage():
			self.setImage("FileBrowser")
		self.setTitle(_("Please select the blu-ray disc"))
		self["key_red"] = StaticText(_("Exit"))
		self["key_green"] = StaticText(_("Ok"))
		self["filelist"] = FileList(directory=config.usage.default_path.value, matchingPattern=r"(?i)^.*\.(iso|img|nrg)$", enableWrapAround=True)
		self["FilelistActions"] = ActionMap(["SetupActions", "ColorActions"], {
			"cancel": self.close,
			"red": self.close,
			"ok": self.ok,
			"green": self.ok
		})

	def ok(self):
		fileName = self["filelist"].getFilename()
		if fileName and fileName.endswith("/") and isdir(join(fileName, "BDMV", "STREAM")):
			self.session.open(BlurayMain, fileName)
		elif self["filelist"].canDescent():
			self["filelist"].descent()
		elif fileName:
			path = join(self["filelist"].getCurrentDirectory(), fileName)
			try:
				if isBluray(path) == 1:
					self.session.open(BlurayMain, path)
			except Exception as err:
				print(f"[BlurayPlayer] Error: Cannot open '{path}'!  ({err})")
