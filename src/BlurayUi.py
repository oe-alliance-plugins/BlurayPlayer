from __future__ import print_function

import os

from enigma import eServiceReference, eTimer, getDesktop, iPlayableService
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
from Tools.BoundFunction import boundFunction
from Tools.Directories import resolveFilename, SCOPE_PLUGINS
from Tools.LoadPixmap import LoadPixmap

from . import (AACS_KEYDB_PATHS, _, findAacsKeyDb, getAudioLanguage,
		getCountryCode, getDiscLanguage, getRegionCode, normalizeLanguage)
from . import blurayinfo


try:
	long(1)
except NameError:
	# Python 3
	def long(value):
		return int(value)


class BlurayPlayer(MoviePlayer):
	def __init__(self, session, service, cur, playnext):
		MoviePlayer.__init__(self, session, service)
		self.skinName = ['BlurayPlayer', 'MoviePlayer']
		self.servicelist = InfoBar.instance and InfoBar.instance.servicelist
		self.__event_tracker = ServiceEventTracker(screen=self, eventmap={
				iPlayableService.evSeekableStatusChanged: self.blurayseekableStatusChanged
			})
		self.cur = cur
		self.playnext = playnext
		self.chapters = []
		self.audioSelectTimer = eTimer()
		self.audioSelectTimer.callback.append(self.selectPreferredAudio)
		self.audioSelectAttempts = 0
		self.onLayoutFinish.append(self.LayoutFinish)

	def LayoutFinish(self):
		service = self.session.nav.getCurrentService()
		if service is not None and self.cur[4] > 2:
			try:
				keyfile = self.cur[8] if len(self.cur) > 8 else None
				for chapter in blurayinfo.getChapters(self.cur[7], self.cur[5], self.playnext, keyfile):
					self.chapters.append(long(chapter))
					self.addMark((long(chapter), self.CUT_TYPE_MARK))
			except Exception as e:
				print('[BlurayPlayer] error in add chapters', e)
		self.audioSelectTimer.start(750, True)

	def blurayseekableStatusChanged(self):
		self.audioSelectAttempts = 0
		self.selectPreferredAudio()

	def selectPreferredAudio(self):
		service = self.session.nav.getCurrentService()
		audio = service and service.audioTracks()
		if audio and audio.getNumberOfTracks():
			n = audio.getNumberOfTracks()
			discLanguages = []
			rawLanguages = self.cur[2] or []
			if not isinstance(rawLanguages, (list, tuple)):
				rawLanguages = (rawLanguages,)
			for value in rawLanguages:
				for language in str(value).split('/'):
					language = normalizeLanguage(language)
					if language:
						discLanguages.append(language)
			priorities = [getAudioLanguage()]
			for setting in (config.autolanguage.audio_autoselect1,
					config.autolanguage.audio_autoselect2,
					config.autolanguage.audio_autoselect3,
					config.autolanguage.audio_autoselect4):
				for value in setting.value.split():
					value = normalizeLanguage(value)
					if len(value) == 3 and value not in priorities:
						priorities.append(value)
			print('[BlurayPlayer] disc audio languages', discLanguages,
					'preferred', priorities)
			for preferred in priorities:
				for track in range(n):
					info = audio.getTrackInfo(track)
					languages = [normalizeLanguage(value) for value in info.getLanguage().split('/')]
					# The native M2TS service exposes no language for some Blu-ray
					# audio tracks.  libbluray still reports the ordered stream
					# languages, so use that metadata for the corresponding track.
					if track < len(discLanguages) and discLanguages[track] not in languages:
						languages.append(discLanguages[track])
					if preferred in languages:
						if track != audio.getCurrentTrack():
							print('[BlurayPlayer] select preferred audio track', track, preferred)
							audio.selectTrack(track)
						return
		self.audioSelectAttempts += 1
		if self.audioSelectAttempts < 8:
			self.audioSelectTimer.start(500, True)

	def handleLeave(self, how):
		if len(self.chapters):
			for chapter in self.chapters:
				try:
					self.removeMark((chapter, self.CUT_TYPE_MARK))
				except Exception:
					pass
			self.chapters = []
		if how == 'ask':
			self.session.openWithCallback(self.leavePlayerConfirmed,
					MessageBox, _('Stop playing this movie?'))
		else:
			self.close(how)

	def leavePlayerConfirmed(self, answer):
		if answer:
			self.close(answer)

	def doEofInternal(self, playing):
		if not self.execing:
			return
		if not playing:
			return
		if self.playnext > 0:
			self.handleLeave('playnext')
		else:
			self.handleLeave(config.usage.on_movie_eof.value)

	def showMovies(self):
		pass

	def audioSelection(self):
		from .BlurayAudioSelection import BlurayAudioSelection
		self.session.open(BlurayAudioSelection, infobar=self,
				languages=self.cur[2], codecs=self.cur[3])


class BlurayMain(Screen):
	screenWidth = getDesktop(0).size().width()
	if screenWidth and screenWidth > 1280:
		skin = """
			<screen position="center,center" size="855,450">
				<widget name="name" position="15,15" size="825,90" halign="center" font="Regular;45" />
				<widget source="list" render="Listbox" position="15,105" size="510,270" \
					scrollbarMode="showOnDemand" >
					<convert type="TemplatedMultiContent" >
					{
						"template": [MultiContentEntryText(pos=(15, 1), size=(510, 45), \
								font=0, flags=RT_HALIGN_LEFT|RT_VALIGN_CENTER, text=0)],
						"fonts": [gFont("Regular", 30)],
						"itemHeight": 45
					}
					</convert>
				</widget>
				<widget name="thumbnail" position="540,105" size="300,170" transparent="1" alphatest="on" />
				<ePixmap position="30,376" size="180,60" pixmap="skin_default/buttons/red.png" \
					transparent="1" alphatest="on" />
				<ePixmap position="337,376" size="180,60" pixmap="skin_default/buttons/green.png" \
					transparent="1" alphatest="on" />
				<ePixmap position="645,376" size="180,60" pixmap="skin_default/buttons/blue.png" \
					transparent="1" alphatest="on" />
				<widget source="key_red" render="Label" position="30,387" zPosition="2" size="180,45" \
					valign="center" halign="center" font="Regular;33" transparent="1" />
				<widget source="key_green" render="Label" position="337,387" zPosition="2" size="180,45" \
					valign="center" halign="center" font="Regular;33" transparent="1" />
				<widget source="key_blue" render="Label" position="645,387" zPosition="2" size="180,45" \
					valign="center" halign="center" font="Regular;33" transparent="1" />
			</screen>"""
	else:
		skin = """
			<screen position="center,center" size="670,300">
				<widget name="name" position="10,10" size="650,60" halign="center" font="Regular;30" />
				<widget source="list" render="Listbox" position="10,70" size="340,180" \
					scrollbarMode="showOnDemand" >
					<convert type="TemplatedMultiContent" >
					{
						"template": [MultiContentEntryText(pos=(10, 1), size=(340, 30), \
								font=0, flags=RT_HALIGN_LEFT|RT_VALIGN_CENTER, text=0)],
						"fonts": [gFont("Regular", 20)],
						"itemHeight": 30
					}
					</convert>
				</widget>
				<widget name="thumbnail" position="360,70" size="300,170" transparent="1" alphatest="on" />
				<ePixmap position="40,251" size="140,40" pixmap="skin_default/buttons/red.png" \
					transparent="1" alphatest="on" />
				<ePixmap position="265,251" size="140,40" pixmap="skin_default/buttons/green.png" \
					transparent="1" alphatest="on" />
				<ePixmap position="490,251" size="140,40" pixmap="skin_default/buttons/blue.png" \
					transparent="1" alphatest="on" />
				<widget source="key_red" render="Label" position="40,258" zPosition="2" size="140,30" \
					valign="center" halign="center" font="Regular;22" transparent="1" />
				<widget source="key_green" render="Label" position="265,258" zPosition="2" size="140,30" \
					valign="center" halign="center" font="Regular;22" transparent="1" />
				<widget source="key_blue" render="Label" position="490,258" zPosition="2" size="140,30" \
					valign="center" halign="center" font="Regular;22" transparent="1" />
			</screen>"""

	def __init__(self, session, res):
		Screen.__init__(self, session)
		self.setTitle(_('Blu-ray player'))
		self.session = session
		self.res = res
		self.name = ''
		self.playnext = 0
		self.aacsKeyFile = None
		self.closeScreen = False
		self['key_red'] = StaticText(_('Exit'))
		self['key_green'] = StaticText(_('Ok'))
		self['key_blue'] = StaticText(_('Settings'))
		self['actions'] = ActionMap(['OkCancelActions', 'ColorActions'],
				{
					'cancel': self.Exit,
					'red': self.Exit,
					'ok': self.Ok,
					'green': self.Ok,
					'blue': self.OpenSettings,
				})
		self['list'] = List([])
		self['name'] = Label()
		self['thumbnail'] = Pixmap()
		self.Timer = eTimer()
		self.Timer.timeout.callback.append(self.enableCloseScreen)
		self.Console = Console()
		self.onLayoutFinish.append(self.LayoutFinish)

	def LayoutFinish(self):
		if self.res[-4:].lower() != '.iso':
			self.OpenDisc()
		else:
			iso_path = self.res.replace(' ', r'\ ')
			self.res = '/media/Bluray_%s' % os.path.splitext(
					iso_path.replace(r'\ ', ''))[0].rsplit('/', 1)[1]
			if os.path.exists(self.res):
				self.Console.ePopen('umount -f %s' % self.res)
			else:
				try:
					os.mkdir(self.res)
				except Exception as e:
					print('[BlurayPlayer] Cannot create', self.res, e)
			self.Console.ePopen('mount -r %s -t udf %s' % (iso_path, self.res),
					self.mountIsoCallback, 0)

	def mountIsoCallback(self, result, retval, extra_args):
		remount = extra_args
		if remount != 0 and len(remount) != 0:
			del self.remountTimer
		if os.path.isdir(os.path.join(self.res, 'BDMV/STREAM/')):
			self.OpenDisc()
		elif remount < 5:
			remount += 1
			self.remountTimer = eTimer()
			self.remountTimer.timeout.callback.append(boundFunction(
					self.mountIsoCallback, None, None, remount))
			self.remountTimer.start(1000, False)
		else:
			self.Exit()

	def OpenDisc(self):
		content = []
		self.aacsKeyFile = None
		if os.path.isdir(os.path.join(self.res, 'AACS')):
			if not config.plugins.blurayplayer.enable_aacs.value:
				content.append((_('AACS support is disabled. Open Settings with the blue button.'),
						[None], None, None, 0, 0))
				self['list'].setList(content)
				self.updateDiscInfo()
				return
			self.aacsKeyFile = findAacsKeyDb()
			if not self.aacsKeyFile:
				content.append((_('AACS key database is missing or unreadable: %s') %
						' or '.join(AACS_KEYDB_PATHS),
						[None], None, None, 0, 0))
				self['list'].setList(content)
				self.updateDiscInfo()
				return
		x = 1
		try:
			titles = blurayinfo.getTitles(self.res, self.aacsKeyFile,
					getDiscLanguage(), getAudioLanguage(), getCountryCode(), getRegionCode())
			titles = self.preferLocalizedMainTitle(titles, getDiscLanguage())
			for title in titles:
				title_entry = _('%d. Duration %d:%02d:%02d %d chapters') % \
						(x, title[0] / 90000 / 3600, title[0] / 90000 % 3600 / 60,
						title[0] / 90000 % 60, title[4])
				playfiles = title[1][1:].split('/')
				languages = title[2][1:].split('/')
				codecs = title[3][1:].split('/')
				content.append((title_entry, playfiles, languages, codecs, title[4], title[5]))
				x += 1
		except Exception as e:
			print('[BlurayPlayer] blurayinfo.getTitles:', e)
			content.append((_('Error in reading titles...'), [None], None, None, 0, 0))
		self['list'].setList(content)
		self.updateDiscInfo()

	def preferLocalizedMainTitle(self, titles, preferredLanguage):
		"""Put the matching seamless-branching variant at the top of the list."""
		if len(titles) < 2 or not preferredLanguage:
			return titles
		longest = max(title[0] for title in titles)
		variants = [title for title in titles if title[0] == longest]
		if len(variants) < 2:
			return titles
		languages = variants[0][2][1:].split('/')
		languages = [normalizeLanguage(value) for value in languages]
		if preferredLanguage not in languages or len(variants) < len(languages):
			return titles
		# Localized seamless-branching playlists are stored in the same order as
		# their primary audio languages.  Prefer the playlist number returned by
		# libbluray and retain the title index as a compatibility fallback.
		variants.sort(key=lambda title: title[6] if len(title) > 6 else title[5])
		preferred = variants[languages.index(preferredLanguage)]
		print('[BlurayPlayer] prefer localized playlist',
				preferred[6] if len(preferred) > 6 else preferred[5], preferredLanguage)
		return [preferred] + [title for title in titles if title is not preferred]

	def updateDiscInfo(self):

		thumbnail = None
		path = os.path.join(self.res, 'BDMV/META/DL/')
		if os.path.exists(path):
			fileSize = 1000000
			for x in os.listdir(path):
				dlFile = os.path.join(path, x)
				if dlFile[-4:] == '.xml':
					try:
						self.name = open(dlFile).read()\
								.split('<di:name>')[1].split('</di:name>')[0]
					except Exception:
						pass
				elif dlFile[-4:] == '.jpg':
					size = os.stat(dlFile).st_size
					if size > 0 and size < fileSize:
						fileSize = size
						thumbnail = dlFile

		if not self.name:
			if self.res[-1:] == '/':
				self.res = self.res[:-1]
			if '/' in self.res:
				self.name = self.res.rsplit('/', 1)[1].replace('Bluray_', '')
			else:
				self.name = 'Bluray'
		self['name'].setText(self.name)

		if not thumbnail:
			thumbnail = resolveFilename(SCOPE_PLUGINS,
					'Extensions/BlurayPlayer/icon.png')
		self['thumbnail'].instance.setScale(1)
		self['thumbnail'].instance.setPixmap(LoadPixmap(thumbnail))

	def OpenSettings(self):
		from .BluraySetup import BluraySetup
		self.session.openWithCallback(self.SettingsClosed, BluraySetup)

	def SettingsClosed(self, *args):
		self.OpenDisc()

	def Ok(self):
		current = self['list'].getCurrent()
		if current and current[1] and current[1][0]:
			servicePath = 'bluray://%s?title=%d' % (self.res, current[5])
			if self.aacsKeyFile:
				servicePath += '&keyfile=%s' % self.aacsKeyFile
			servicePath += '&menu=%s&audio=%s&country=%s&region=%d' % (
					getDiscLanguage(), getAudioLanguage(), getCountryCode(), getRegionCode())
			ref = eServiceReference(3, 0, servicePath)
			ref.setName('%s - %d' % (self.name, current[5] + 1))
			self.Timer.start(20000, True)
			current += (self.res, self.aacsKeyFile)
			self.session.openWithCallback(self.MoviePlayerCallback,
					BlurayPlayer, service=ref,
					cur=current, playnext=-1)

	def enableCloseScreen(self):
		self.closeScreen = True

	def MoviePlayerCallback(self, how):
		if how == 'playnext':
			self.Ok()
		else:
			self.playnext = 0
			if how == 'loop' and self['list'].getIndex() < self['list'].count() - 1:
				self['list'].selectNext()
				self.Ok()
			elif how == 'repeatcurrent':
				self.Ok()
			else:
				if self.closeScreen:
					self.Exit()
				else:
					self.Timer.stop()

	def Exit(self):
		if '/media/Bluray_' in self.res:
			Console().ePopen('umount -f %s' % self.res, self.umountIsoCallback)
		else:
			self.close()

	def umountIsoCallback(self, result, retval, extra_args):
		try:
			os.rmdir(self.res)
		except Exception as e:
			print('[BlurayPlayer] Cannot remove', self.res, e)
		self.close()
