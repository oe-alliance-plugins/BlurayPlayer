from __future__ import print_function

from os.path import isdir, join

from Components.ActionMap import ActionMap
from Components.config import config
from Components.FileList import FileList
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen

from . import _, blurayinfo
from .BlurayUi import BlurayMain


class BlurayPlayerDirBrowser(Screen):
	def __init__(self, session):
		Screen.__init__(self, session)
		self.session = session
		self.skinName = ['BlurayPlayerDirBrowser', 'FileBrowser']
		if hasattr(self, "setImage") and not self.getImage():
			self.setImage("FileBrowser")
		self['key_red'] = StaticText(_('Exit'))
		self['key_green'] = StaticText(_('Ok'))
		self['filelist'] = FileList(directory=config.usage.default_path.value,
				matchingPattern=r'(?i)^.*\.(iso)', enableWrapAround=True)
		self['FilelistActions'] = ActionMap(['SetupActions', 'ColorActions'],
				{
					'cancel': self.close,
					'red': self.close,
					'ok': self.ok,
					'green': self.ok
				})
		self.setTitle(_('Please select the blu-ray disc'))

	def ok(self):
		fileName = self['filelist'].getFilename()
		if fileName and fileName[-1:] == '/' and \
				isdir(join(fileName, 'BDMV', 'STREAM')):
			self.session.open(BlurayMain, fileName)
		elif self['filelist'].canDescent():
			self['filelist'].descent()
		elif fileName and fileName[-1:] != '/':
			currentDir = self['filelist'].getCurrentDirectory()
			isoPath = join(currentDir, fileName)
			try:
				if blurayinfo.isBluray(isoPath) == 1:
					self.session.open(BlurayMain, isoPath)
			except Exception as e:
				print("[BlurayPlayer] Error on open iso:", e)
