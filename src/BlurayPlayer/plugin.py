# Loaded at the start of enigma2: only the descriptors and the hook of the movie list. The own modules
# are imported when they are needed.
from os.path import basename, dirname, exists, isdir, isfile, join

from Components.Harddisk import harddiskmanager
from Components.Scanner import ScanPath, Scanner
from Plugins.Plugin import PluginDescriptor
from Screens.MovieSelection import MovieSelection

from . import IMAGE_EXTENSIONS, _


class BlurayScanner(Scanner):
	def checkFile(self, item):
		return basename(item.path).lower() == "index.bdmv" and exists(item.path) and isdir(join(dirname(item.path), "STREAM"))


class BlurayPlugin:
	def __init__(self):
		self.movieGotFilename = None
		self.movieItemSelected = None

	def isDiscFolder(self, path):
		return isdir(join(path, "BDMV", "STREAM"))

	def isDiscImage(self, path):
		from .blurayinfo import isBluray
		return isBluray(path) == 1

	def openDisc(self, session, path):
		from .BlurayUi import BlurayMain
		session.open(BlurayMain, path)

	def openBrowser(self, session, **kwargs):
		from .BlurayPlayerDirBrowser import BlurayPlayerDirBrowser
		session.open(BlurayPlayerDirBrowser)

	def getMountpoint(self):
		cd = harddiskmanager.getCD()
		mountpoint = harddiskmanager.getAutofsMountpoint(cd) if cd else None
		return mountpoint if mountpoint and self.isDiscFolder(mountpoint) else None

	def playDisc(self, session, **kwargs):
		mountpoint = self.getMountpoint()
		if mountpoint:
			self.openDisc(session, mountpoint)

	def mainMenu(self, menuid, **kwargs):
		return [(_("Blu-ray player"), self.playDisc, "bluray_player", 47)] if menuid == "mainmenu" and self.getMountpoint() else []

	def scanOpen(self, files, session, **kwargs):
		for item in files:
			mountpoint = dirname(dirname(item.path))
			if basename(item.path).lower() == "index.bdmv" and self.isDiscFolder(mountpoint):
				self.openDisc(session, mountpoint)
				break

	def fileScan(self, **kwargs):
		return [BlurayScanner(mimetypes=None, paths_to_scan=[ScanPath(path=x, with_subdirs=False) for x in ("BDMV", "bdmv")], name="Blu-ray", description=_("Blu-ray player"), openfnc=self.scanOpen)]

	def hookMovieSelection(self):
		# Images whose movie list knows the plugin (OpenViX and others) have playAsBLURAY and need no hook.
		if self.movieGotFilename is None and not hasattr(MovieSelection, "playAsBLURAY"):
			self.movieGotFilename = MovieSelection.gotFilename
			self.movieItemSelected = MovieSelection.itemSelectedCheckTimeshiftCallback
			MovieSelection.gotFilename = gotFilename
			MovieSelection.itemSelectedCheckTimeshiftCallback = itemSelectedCheckTimeshiftCallback


blurayPlugin = BlurayPlugin()


def gotFilename(self, res, selItem=None):  # Method of MovieSelection, a folder was selected.
	if res and blurayPlugin.isDiscFolder(res):
		try:
			blurayPlugin.openDisc(self.session, res)
			return
		except Exception as err:
			print(f"[BlurayPlayer] Error: Cannot open '{res}'!  ({err})")
	blurayPlugin.movieGotFilename(self, res, selItem)


def itemSelectedCheckTimeshiftCallback(self, ext, path, answer):  # Method of MovieSelection, a file was selected.
	if answer and ext in IMAGE_EXTENSIONS and isfile(path):
		try:
			if blurayPlugin.isDiscImage(path):
				blurayPlugin.openDisc(self.session, path)
				return
		except Exception as err:
			print(f"[BlurayPlayer] Error: Cannot open '{path}'!  ({err})")
	blurayPlugin.movieItemSelected(self, ext, path, answer)


def Plugins(**kwargs):
	blurayPlugin.hookMovieSelection()
	entry = {"name": _("Blu-ray player"), "description": _("Watch blu-ray discs in folder or iso")}
	return [
		PluginDescriptor(where=PluginDescriptor.WHERE_PLUGINMENU, icon="plugin.png", fnc=blurayPlugin.openBrowser, **entry),  # Drawn for WQHD, the plugin browser scales it.
		PluginDescriptor(where=PluginDescriptor.WHERE_FILESCAN, needsRestart=False, fnc=blurayPlugin.fileScan),
		PluginDescriptor(where=PluginDescriptor.WHERE_MENU, needsRestart=False, fnc=blurayPlugin.mainMenu, **entry)
	]
