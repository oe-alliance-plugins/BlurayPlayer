from bisect import insort
from html import unescape
from os import listdir, mkdir, rmdir
from os.path import basename, exists, getsize, isdir, join, splitext
from re import search

from enigma import eServiceReference, eTimer, iPlayableService, loadJPG

from Components.ActionMap import ActionMap
from Components.config import config
from Components.Console import Console
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.ServiceEventTracker import ServiceEventTracker
from Components.Sources.List import List
from Components.Sources.StaticText import StaticText
from Screens.InfoBar import InfoBar, MoviePlayer
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from . import IMAGE_EXTENSIONS, PLUGINPATH, _
from .BlurayHelper import blurayHelper
from .blurayinfo import getChapters, getTitles

try:
	from Screens.InfoBarGenerics import delResumePoint
except ImportError:  # OpenViX, OpenBh
	from Screens.InfoBarGenerics import resumePointsInstance
	delResumePoint = resumePointsInstance.delResumePoint


class BlurayPlayer(MoviePlayer):
	def __init__(self, session, service, title, clip=-1, playNext=False):
		self.chapters = []
		MoviePlayer.__init__(self, session, service)
		self.skinName = ["BlurayPlayer", "MoviePlayer"]
		self.servicelist = InfoBar.instance and InfoBar.instance.servicelist
		self.blurayTitle = title  # See BlurayMain.readTitles().
		self.clip = clip  # Number of the m2ts file, -1: the whole title.
		self.playNext = playNext  # There is another m2ts file after this one.
		self.startPosition = 0
		self.audioSelected = False
		self.audioSelectAttempts = 0
		self.audioSelectTimer = eTimer()
		self.audioSelectTimer.callback.append(self.selectPreferredAudio)
		self.blurayEventTracker = ServiceEventTracker(screen=self, eventmap={iPlayableService.evSeekableStatusChanged: self.startAudioSelect})
		self.onLayoutFinish.append(self.addChapters)
		self.onClose.append(self.audioSelectTimer.stop)

	def addChapters(self):
		if self.blurayTitle["chapters"] > 2:
			try:
				self.chapters = getChapters(self.blurayTitle["path"], self.blurayTitle["index"], self.clip, self.blurayTitle["keyDb"])
			except Exception as err:
				print(f"[BlurayPlayer] Error: Cannot read the chapters!  ({err})")
			self.addChapterMarks()
			self.uploadCuesheet()  # Shows them in the progress bar.
		self.audioSelectTimer.start(750, True)

	def addChapterMarks(self):
		for mark in [(x, self.CUT_TYPE_MARK) for x in self.chapters]:
			if mark not in self.cut_list:
				insort(self.cut_list, mark)

	def downloadCuesheet(self):  # Enigma2 replaces the list after the start, a bluray:// service has none.
		MoviePlayer.downloadCuesheet(self)
		self.addChapterMarks()

	def startAudioSelect(self):
		self.audioSelectAttempts = 0
		self.selectPreferredAudio()

	def doSeek(self, pts):  # Enigma2 calls it to resume the movie.
		self.startPosition = pts
		MoviePlayer.doSeek(self, pts)

	def selectPreferredAudio(self):
		service = None if self.audioSelected else self.session.nav.getCurrentService()
		audio = service and service.audioTracks()
		if audio and audio.getNumberOfTracks():
			tracks = []
			for track, code in enumerate(blurayHelper.getTrackLanguages(audio, self.blurayTitle)):
				tracks.append([blurayHelper.normalizeLanguage(x) for x in audio.getTrackInfo(track).getLanguage().split("/")] + [code])
			for code in blurayHelper.getAudioLanguages():
				track = next((x for x, languages in enumerate(tracks) if code in languages), None)
				if track is not None:
					if track != audio.getCurrentTrack():
						print(f"[BlurayPlayer] Select audio track {track} ({code}).")
						audio.selectTrack(track)
						# The change drops the data the decoder already has, that can be minutes. Its position is wrong until it plays.
						seek = service.seek()
						if seek:
							seek.seekTo(self.startPosition)
					self.audioSelected = True
					return
		self.audioSelectAttempts += 1
		if not self.audioSelected and self.audioSelectAttempts < 8:
			self.audioSelectTimer.start(500, True)

	def handleLeave(self, how):
		if how == "ask":
			self.session.openWithCallback(self.leavePlayerConfirmed, MessageBox, _("Stop playing this movie?"))
		elif how != "pause":  # Enigma2 keeps the last picture, the player stays open.
			self.finishPlayer(how)

	def leavePlayerConfirmed(self, answer):
		if answer:
			self.finishPlayer(answer)

	def finishPlayer(self, how):
		if self.chapters:  # They belong to the disc, do not leave them in a cuts file.
			self.cut_list = [x for x in self.cut_list if x[1] != self.CUT_TYPE_MARK or x[0] not in self.chapters]
			self.chapters = []
			self.uploadCuesheet()
		self.close(how)

	def doEofInternal(self, playing):
		if self.execing and playing:
			ref = self.session.nav.getCurrentlyPlayingServiceOrGroup()
			if ref:
				delResumePoint(ref)
			self.handleLeave("playnext" if self.playNext else config.usage.on_movie_eof.value)

	def showMovies(self):
		pass

	def audioSelection(self):
		from .BlurayAudioSelection import BlurayAudioSelection  # Only needed with the audio key.
		self.session.open(BlurayAudioSelection, infobar=self, title=self.blurayTitle)


class BlurayMain(Screen):
	# For skinners: "name" (Label), "list" (List, text 0 is the title), "thumbnail" (Pixmap), key_red, key_green, key_yellow, key_blue.
	skin = """
	<screen name="BlurayMain" position="center,center" size="860,400" resolution="1280,720">
		<widget name="name" position="20,10" size="820,60" font="Regular;30" halign="center" valign="center" />
		<widget source="list" render="Listbox" position="20,80" size="500,245" scrollbarMode="showOnDemand">
			<convert type="TemplatedMultiContent">
				{
				"template": [MultiContentEntryText(pos=(10, 0), size=(480, 35), font=0, flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER, text=0)],
				"fonts": [gFont("Regular", 22)],
				"itemHeight": 35
				}
			</convert>
		</widget>
		<widget name="thumbnail" position="540,117" size="300,170" alphatest="blend" />
		<eLabel position="20,385" size="200,4" backgroundColor="#c00000" />
		<eLabel position="230,385" size="200,4" backgroundColor="#00a000" />
		<eLabel position="440,385" size="200,4" backgroundColor="#c0a000" />
		<eLabel position="650,385" size="200,4" backgroundColor="#0050c0" />
		<widget source="key_red" render="Label" position="20,350" size="200,32" font="Regular;20" halign="center" valign="center" />
		<widget source="key_green" render="Label" position="230,350" size="200,32" font="Regular;20" halign="center" valign="center" />
		<widget source="key_yellow" render="Label" position="440,350" size="200,32" font="Regular;20" halign="center" valign="center" />
		<widget source="key_blue" render="Label" position="650,350" size="200,32" font="Regular;20" halign="center" valign="center" />
	</screen>"""

	MAX_PICTURE_SIZE = 1000000
	SERVICE_M2TS = 3  # eServiceReference.idServiceM2TS, OpenViX does not have the name.

	def __init__(self, session, res):
		Screen.__init__(self, session)
		self.setTitle(_("Blu-ray player"))
		self.name, extension = splitext(basename(res.rstrip("/")))
		self.imagePath = res if extension.lower() in IMAGE_EXTENSIONS and not isdir(res) else None
		if self.imagePath:
			# The service reference uses "?" as separator.
			self.path = join("/media", f"Bluray_{self.name.replace(' ', '').replace('?', '')}")
		else:
			self.path = res.rstrip("/")
			self.name += extension  # A dot in the name of a folder.
		self.keyDb = None
		self.clip = 0
		self.closeAfterMovie = False
		self["key_red"] = StaticText(_("Exit"))
		self["key_green"] = StaticText(_("Ok"))
		self["key_yellow"] = StaticText(_("Settings"))
		self["key_blue"] = StaticText(_("Info"))
		self["actions"] = ActionMap(["OkCancelActions", "ColorActions", "InfoActions", "MenuActions"], {
			"cancel": self.keyCancel,
			"red": self.keyCancel,
			"ok": self.keyOk,
			"green": self.keyOk,
			"yellow": self.keySettings,
			"blue": self.keyInfo,
			"info": self.keyInfo,
			"menu": self.keySettings
		})
		self["list"] = List([])
		self["name"] = Label()
		self["thumbnail"] = Pixmap()
		self.console = Console()
		self.closeTimer = eTimer()
		self.closeTimer.callback.append(self.enableClose)
		self.mountChecks = 5
		self.mountTimer = eTimer()
		self.mountTimer.callback.append(self.checkMount)
		self.onLayoutFinish.append(self.layoutFinished)
		self.onClose.append(self.closeTimer.stop)
		self.onClose.append(self.mountTimer.stop)

	def layoutFinished(self):
		if not self.imagePath:
			self.openDisc()
		elif exists(self.path):
			self.console.ePopen(("/bin/umount", "/bin/umount", "-l", self.path), self.mountImage)
		else:
			try:
				mkdir(self.path)
			except OSError as err:
				print(f"[BlurayPlayer] Error: Cannot create '{self.path}'!  ({err})")
			self.mountImage()

	def mountImage(self, *args):
		self.console.ePopen(("/bin/mount", "/bin/mount", "-r", "-t", "udf", self.imagePath, self.path), self.mountFinished)

	def mountFinished(self, result, retVal, extraArgs):
		if retVal:
			print(f"[BlurayPlayer] Error: Cannot mount '{self.imagePath}'!  ({retVal}: {result})")
			self.mountChecks = 0
		self.checkMount()

	def checkMount(self):
		if self.mountChecks and not isdir(join(self.path, "BDMV", "STREAM")):
			self.mountChecks -= 1
			self.mountTimer.start(1000, True)
		else:
			self.openDisc()  # Without a mounted disc the list shows the error.

	def openDisc(self):
		self.keyDb = None
		error = None
		if blurayHelper.hasBlurayService and isdir(join(self.path, "AACS")):
			self.keyDb = blurayHelper.findKeyDb()
			if not config.plugins.blurayplayer.enable_aacs.value:
				error = _("AACS support is disabled in the settings.")
			elif not self.keyDb:
				error = _("AACS key database is missing or unreadable.")
		self["list"].setList([(error, None)] if error else self.readTitles())
		self.showDiscInfo()

	def readTitles(self):
		titles = []
		try:
			discTitles = getTitles(self.path, self.keyDb, blurayHelper.getDiscLanguage(), blurayHelper.getAudioLanguages()[0], blurayHelper.getCountry(), blurayHelper.getRegion())
			for number, title in enumerate(self.preferLocalizedTitle(discTitles), 1):
				duration, files, languages, codecs, chapters, index = title[:6]
				seconds = duration // 90000
				text = _("%d. Duration %d:%02d:%02d %d chapters") % (number, seconds // 3600, seconds % 3600 // 60, seconds % 60, chapters)
				titles.append((text, {
					"path": self.path,
					"keyDb": self.keyDb,
					"index": index,
					"chapters": chapters,
					"files": files[1:].split("/"),
					"languages": languages[1:].split("/"),
					"codecs": codecs[1:].split("/")
				}))
		except Exception as err:
			print(f"[BlurayPlayer] Error: Cannot read the titles of '{self.path}'!  ({err})")
			titles = [(_("Error in reading titles..."), None)]
		return titles

	def preferLocalizedTitle(self, titles):
		# Some discs have one version of the movie for each language, the playlists have the same order as
		# the audio languages. Put the matching one at the top.
		longest = max((x[0] for x in titles), default=0)
		variants = sorted([x for x in titles if x[0] == longest], key=lambda x: x[6])
		if len(variants) > 1:
			languages = [blurayHelper.normalizeLanguage(x) for x in variants[0][2][1:].split("/")]
			language = blurayHelper.getDiscLanguage()
			if language in languages and len(variants) >= len(languages):
				preferred = variants[languages.index(language)]
				titles = [preferred] + [x for x in titles if x is not preferred]
		return titles

	def showDiscInfo(self):
		path = join(self.path, "BDMV", "META", "DL")
		pictures = []
		try:
			files = sorted(listdir(path)) if isdir(path) else []
			self.name = self.readDiscName(path, [x for x in files if x.lower().endswith(".xml")]) or self.name
			# The largest picture, but nothing that takes long to decode.
			pictures = sorted([(getsize(join(path, x)), x) for x in files if x.lower().endswith(".jpg")])
			pictures = [x for size, x in pictures if 0 < size < self.MAX_PICTURE_SIZE]
		except OSError as err:
			print(f"[BlurayPlayer] Error: Cannot read '{path}'!  ({err})")
		self["name"].setText(self.name)
		# LoadPixmap does not accept a ".JPG".
		picture = loadJPG(join(path, pictures[-1]), 0) if pictures else None
		self["thumbnail"].instance.setScale(1)
		self["thumbnail"].instance.setPixmap(picture or LoadPixmap(join(PLUGINPATH, "icon.png"), cached=False))

	def readDiscName(self, path, files):
		def order(name):  # bdmt_deu.xml: the language of the disc, then English, then any.
			code = blurayHelper.normalizeLanguage(splitext(name)[0][-3:])
			return code != discLanguage, code != "eng"

		discLanguage = blurayHelper.getDiscLanguage()
		discName = ""
		for name in sorted(files, key=order):
			with open(join(path, name), encoding="utf-8", errors="replace") as fd:
				match = search(r"<di:name>([^<]+)</di:name>", fd.read())
			discName = unescape(match.group(1)).strip() if match else ""
			if discName:
				break
		return discName

	def keySettings(self):
		from .BluraySetup import BluraySetup  # Only needed with the settings key.
		self.session.openWithCallback(self.settingsClosed, BluraySetup)

	def keyInfo(self):
		from .BlurayAbout import BlurayAbout  # Only needed with the info key.
		self.session.open(BlurayAbout)

	def settingsClosed(self, *args):
		self.openDisc()

	def keyOk(self):
		current = self["list"].getCurrent()
		title = current and current[1]
		if title:
			if blurayHelper.hasBlurayService:
				clip = -1
				playNext = False
				keyFile = f"&keyfile={title['keyDb']}" if title["keyDb"] else ""
				path = f"bluray://{title['path']}?title={title['index']}{keyFile}&menu={blurayHelper.getDiscLanguage()}&audio={blurayHelper.getAudioLanguages()[0]}&country={blurayHelper.getCountry()}&region={blurayHelper.getRegion()}"
			else:  # Play the m2ts files of the title one after the other.
				clip = self.clip
				playNext = clip + 1 < len(title["files"])
				path = join(title["path"], "BDMV", "STREAM", f"{title['files'][clip]}.m2ts")
			ref = eServiceReference(self.SERVICE_M2TS, 0, path)
			ref.setName(f"{self.name} - {title['index'] + 1}")
			self.closeTimer.start(20000, True)
			self.session.openWithCallback(self.playerClosed, BlurayPlayer, service=ref, title=title, clip=clip, playNext=playNext)

	def enableClose(self):
		self.closeAfterMovie = True

	def playerClosed(self, how=None):
		if how == "playnext":
			self.clip += 1
			self.keyOk()
		else:
			self.clip = 0
			if how == "loop" and self["list"].getIndex() < self["list"].count() - 1:
				self["list"].selectNext()
				self.keyOk()
			elif how == "repeatcurrent":
				self.keyOk()
			elif self.closeAfterMovie:
				self.keyCancel()
			else:
				self.closeTimer.stop()

	def keyCancel(self):
		self["actions"].setEnabled(False)  # The unmount takes a moment.
		if self.imagePath:
			# The player may still have a file open, -l detaches the image anyway.
			self.console.ePopen(("/bin/umount", "/bin/umount", "-l", self.path), self.unmountFinished)
		else:
			self.close()

	def unmountFinished(self, result, retVal, extraArgs):
		try:
			rmdir(self.path)
		except OSError as err:
			print(f"[BlurayPlayer] Error: Cannot remove '{self.path}'!  ({err})")
		self.close()
