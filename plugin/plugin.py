from . import _, __version__
from Components.ActionMap import ActionMap
from Components.Sources.List import List
from Components.config import ConfigDirectory
from Plugins.Plugin import PluginDescriptor
from Screens.LocationBox import LocationBox
from Screens.Screen import Screen
from Screens.Setup import Setup

from .subtitles import E2SubsSeeker, SubsSearch, initSubsSettings, SubsSearchSettings
from .subtitlesdvb import SubsSupportDVB

# setup.xml and OpenWebif need the config entries before any plugin screen is opened
initSubsSettings()


class SubsSupportSetup(Setup):
    def __init__(self, session, setup="SubsSupport"):
        Setup.__init__(self, session, setup, plugin="Extensions/SubsSupport", PluginLanguageDomain="SubsSupport")

    def keySelect(self):
        item = self.getCurrentItem()
        if isinstance(item, ConfigDirectory):
            def pathSelected(path):
                if path:
                    item.value = path
                    self["config"].invalidateCurrent()

            self.session.openWithCallback(pathSelected, LocationBox, text=self.getCurrentEntry(), currDir=item.value)
        else:
            Setup.keySelect(self)


def openSubtitlesSearch(session, **kwargs):
    settings = initSubsSettings().search
    eventList = []
    eventNow = session.screen["Event_Now"].getEvent()
    eventNext = session.screen["Event_Next"].getEvent()
    if eventNow:
        eventList.append(eventNow.getEventName())
    if eventNext:
        eventList.append(eventNext.getEventName())
    session.open(SubsSearch, E2SubsSeeker(session, settings), settings, searchTitles=eventList, standAlone=True)


def openSubtitlesPlayer(session, **kwargs):
    SubsSupportDVB(session)


def openSubsSupportSettings(session, **kwargs):
    session.open(SubsSupportSettings, initSubsSettings().search)


class SubsSupportSettings(Screen):
    skin = """
        <screen position="center,center" size="600,220" resolution="1280,720">
            <widget source="menuList" render="Listbox" scrollbarMode="showOnDemand" position="10,30" size="580,180" zPosition="3" transparent="1" >
                <convert type="TemplatedMultiContent">
                    {"templates":
                        {"default": (30, [
                            MultiContentEntryText(pos=(0, 0), size=(580, 30), font = 0, flags=RT_HALIGN_LEFT|RT_VALIGN_CENTER|RT_WRAP, text=0, color=0xFFFFFF)
                        ], True, "showOnDemand"),
                        },
                    "fonts": [gFont("Regular", 23)],
                    "itemHeight": 30
                    }
                </convert>
            </widget>
        </screen>
        """

    def __init__(self, session, searchSettings):
        Screen.__init__(self, session)
        self.searchSettings = searchSettings
        self["menuList"] = List()
        self["actionmap"] = ActionMap(["OkCancelActions", "DirectionActions"],
        {
            "up": self["menuList"].selectNext,
            "down": self["menuList"].selectPrevious,
            "ok": self.confirmSelection,
            "cancel": self.close,
        })
        self.onLayoutFinish.append(self.layoutFinished)
        self.setTitle("%s (%s)" % (_("SubsSupport settings"), __version__))

    def layoutFinished(self):
        self["menuList"].setList([
            (_("Settings"), "settings"),
            (_("Providers"), "providers"),
            (_("Embedded subtitles settings"), "embedded"),
            (_("Search settings"), "search")])

    def confirmSelection(self):
        selection = self["menuList"].getCurrent()[1]
        if selection == "search":
            self.session.open(SubsSearchSettings, self.searchSettings, E2SubsSeeker(self.session, self.searchSettings, True), True)
        elif selection == "embedded":
            self.session.open(Setup, "Subtitle")
        elif selection == "providers":
            self.session.open(SubsSupportSetup, "SubsSupportProviders")
        else:
            self.session.open(SubsSupportSetup)


def Plugins(**kwargs):
    from enigma import getDesktop
    screenwidth = getDesktop(0).size().width()
    if screenwidth >= 1920:  # FHD icons from FHD up
        iconSET = 'ss_set_FHD.png'
        iconDWN = 'ss_dwn_FHD.png'
        iconPLY = 'ss_ply_FHD.png'
    else:
        iconSET = 'ss_set_HD.png'
        iconDWN = 'ss_dwn_HD.png'
        iconPLY = 'ss_ply_HD.png'

    return [
        PluginDescriptor(name=_('SubsSupport settings'), icon=iconSET, description=_('Change subssupport settings'), where=PluginDescriptor.WHERE_PLUGINMENU, fnc=openSubsSupportSettings),
        PluginDescriptor(name=_('SubsSupport downloader'), icon=iconDWN, description=_('Download subtitles for your videos'), where=PluginDescriptor.WHERE_PLUGINMENU, fnc=openSubtitlesSearch),
        PluginDescriptor(name=_('SubsSupport DVB player'), icon=iconPLY, description=_('watch DVB broadcast with subtitles'), where=PluginDescriptor.WHERE_PLUGINMENU, fnc=openSubtitlesPlayer),
        PluginDescriptor(name=_('SubsSupport settings'), where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=openSubsSupportSettings),
        PluginDescriptor(name=_('SubsSupport downloader'), where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=openSubtitlesSearch),
        PluginDescriptor(name=_('SubsSupport DVB player'), where=PluginDescriptor.WHERE_EXTENSIONSMENU, fnc=openSubtitlesPlayer)
           ]
