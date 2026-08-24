from Components.ConfigList import ConfigListScreen
from Components.Label import Label
from Components.config import config, configfile, getConfigListEntry
from Screens.Screen import Screen

from . import AACS_DATABASE_URL, AACS_KEYDB_PATHS, _, findAacsKeyDb


class BluraySetup(ConfigListScreen, Screen):
	skin = """
		<screen position="center,center" size="720,420" title="Blu-ray player settings">
			<widget name="config" position="20,20" size="680,160" scrollbarMode="showOnDemand" />
			<widget name="status" position="20,195" size="680,100" font="Regular;22" />
			<ePixmap position="90,350" size="210,60" pixmap="skin_default/buttons/red.png"
				transparent="1" alphatest="on" />
			<ePixmap position="420,350" size="210,60" pixmap="skin_default/buttons/green.png"
				transparent="1" alphatest="on" />
			<widget source="key_red" render="Label" position="90,360" zPosition="2" size="210,40"
				valign="center" halign="center" font="Regular;28" transparent="1" />
			<widget source="key_green" render="Label" position="420,360" zPosition="2" size="210,40"
				valign="center" halign="center" font="Regular;28" transparent="1" />
		</screen>"""

	def __init__(self, session):
		Screen.__init__(self, session)
		self.setTitle(_('Blu-ray player settings'))
		self['status'] = Label()
		entries = [
			getConfigListEntry(_('Enable AACS support'),
				config.plugins.blurayplayer.enable_aacs,
				_('Use a user-provided AACS key database for protected Blu-ray discs.')),
			getConfigListEntry(_('Disc and menu language'),
				config.plugins.blurayplayer.disc_language,
				_('Select the language used for localized video, menus and subtitles.')),
			getConfigListEntry(_('Preferred audio language'),
				config.plugins.blurayplayer.audio_language,
				_('Select the audio track to use when playback starts.')),
			getConfigListEntry(_('Blu-ray region'),
				config.plugins.blurayplayer.region,
				_('Select the player region reported to the disc.')),
		]
		ConfigListScreen.__init__(self, entries, session=session,
				on_change=self.updateStatus, fullUI=True)
		self.onLayoutFinish.append(self.updateStatus)

	def updateStatus(self):
		keydb = findAacsKeyDb()
		if keydb:
			status = _('AACS key database found: %s') % keydb
		else:
			status = (_('Copy your legally obtained KEYDB.cfg to: %s') %
					(' or '.join(AACS_KEYDB_PATHS)))
		status += '\n' + _('Database information: %s') % AACS_DATABASE_URL
		self['status'].setText(status)

	def keySave(self):
		config.plugins.blurayplayer.enable_aacs.save()
		config.plugins.blurayplayer.disc_language.save()
		config.plugins.blurayplayer.audio_language.save()
		config.plugins.blurayplayer.region.save()
		configfile.save()
		self.close(True)
