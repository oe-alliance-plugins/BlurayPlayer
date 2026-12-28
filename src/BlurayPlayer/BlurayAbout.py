from os.path import join

from Components.ActionMap import HelpableActionMap
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Screens.HelpMenu import HelpableScreen
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from . import PLUGINPATH, _, __version__
from .BlurayHelper import blurayHelper


class BlurayAbout(Screen, HelpableScreen):
	# For skinners: "logo" (Pixmap), "title", "description", "names", "values" (Label), key_red.
	skin = """
	<screen name="BlurayAbout" position="center,center" size="860,400" resolution="1280,720">
		<widget name="logo" position="20,20" size="150,60" alphatest="blend" />
		<widget name="title" position="190,14" size="650,40" font="Regular;30" valign="center" />
		<widget name="description" position="190,54" size="650,30" font="Regular;20" valign="center" />
		<eLabel position="20,96" size="820,1" backgroundColor="#00808080" />
		<widget name="names" position="20,112" size="230,225" font="Regular;20" />
		<widget name="values" position="260,112" size="580,225" font="Regular;20" />
		<eLabel position="20,385" size="200,4" backgroundColor="#c00000" />
		<widget source="key_red" render="Label" position="20,350" size="200,32" font="Regular;20" halign="center" valign="center" />
	</screen>"""

	def __init__(self, session):
		Screen.__init__(self, session)
		HelpableScreen.__init__(self)
		title = _("About Blu-ray player")
		self.setTitle(title)
		lines = (
			(_("Version"), __version__),
			(_("License"), "GNU General Public License v2 (GPLv2)"),
			(_("Author"), "Taapat"),
			(_("Contributors"), "Madars Auns, thawtes, atvcaptain, persianpros,"),
			("", "original-birdman, Pr2, RobvanderDoes, Masta2002"),
			(_("Playback"), _("Blu-ray service of Enigma2") if blurayHelper.hasBlurayService else _("m2ts files of the disc")),
			(_("Source code"), "github.com/oe-alliance-plugins/BlurayPlayer")
		)
		self["logo"] = Pixmap()
		self["title"] = Label(_("Blu-ray player"))
		self["description"] = Label(_("Watch blu-ray discs in folder or iso"))
		self["names"] = Label("\n".join(x[0] for x in lines))
		self["values"] = Label("\n".join(x[1] for x in lines))
		self["key_red"] = StaticText(_("Close"))
		self["actions"] = HelpableActionMap(self, ["OkCancelActions", "ColorActions"], {
			"ok": (self.close, _("Close")),
			"cancel": (self.close, _("Close")),
			"red": (self.close, _("Close"))
		}, prio=-1, description=title)
		self.onLayoutFinish.append(self.showLogo)

	def showLogo(self):
		self["logo"].instance.setScale(1)
		self["logo"].instance.setPixmap(LoadPixmap(join(PLUGINPATH, "plugin.png")))
