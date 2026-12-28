from Screens.AudioSelection import PAGE_AUDIO, AudioSelection
from Tools.ISO639 import LanguageCodes

from . import _
from .BlurayHelper import blurayHelper


class BlurayAudioSelection(AudioSelection):
	def __init__(self, session, infobar, title):
		self.blurayTitle = title
		AudioSelection.__init__(self, session, infobar, PAGE_AUDIO)
		self.skinName = ["BlurayAudioSelection", "AudioSelection"]

	def changeAudio(self, audio):
		# Enigma2 seeks back to the position after the change, but not with a bluray:// service: the movie would jump
		# to the end of the buffered data.
		service = self.session.nav.getCurrentService()
		tracks = service and service.audioTracks()
		seek = service.seek() if tracks and blurayHelper.hasBlurayService and tracks.getCurrentTrack() != int(audio) else None
		error, position = seek.getPlayPosition() if seek else (1, 0)
		AudioSelection.changeAudio(self, audio)
		if not error:
			seek.seekTo(position)

	def fillList(self, arg=None):
		AudioSelection.fillList(self, arg)
		service = self.session.nav.getCurrentService()
		audio = service and service.audioTracks()
		if audio and self.settings.menupage.value == PAGE_AUDIO:
			# The service knows no language for some tracks, use the one of the disc.
			languages = blurayHelper.getTrackLanguages(audio, self.blurayTitle)
			index = self["streams"].getIndex()
			streams = []
			for stream in self["streams"].list:
				code = languages[stream[0]] if isinstance(stream[0], int) and stream[0] < len(languages) else ""
				if code and not audio.getTrackInfo(stream[0]).getLanguage():
					stream = stream[:4] + (_(LanguageCodes[code][0]) if code in LanguageCodes else code,) + stream[5:]
				streams.append(stream)
			self["streams"].list = streams
			self["streams"].setIndex(index)
