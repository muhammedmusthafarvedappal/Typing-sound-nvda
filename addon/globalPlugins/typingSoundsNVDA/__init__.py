# -*- coding: UTF-8 -*-
# Typing Sounds NVDA - global plugin
# Copyright (C) 2026 Muhammed Musthafa RV Edappal
# This file is covered by the GNU General Public License version 2.
# See the file COPYING.txt for more details.
#
# Plays a short, distinct .wav cue for every typed character:
# each lowercase letter, capital letter, digit and symbol has its own sound,
# plus special sounds for Space, Enter, Backspace and Tab.
# Non-ASCII characters (Malayalam, Tamil, Arabic, etc.) use a set of extra sounds.
# No settings panel: it works as soon as NVDA restarts after installation.

import os

import addonHandler
import globalPluginHandler
import nvwave
from logHandler import log

from .charmap import allSoundNames, soundNameFor

addonHandler.initTranslation()

_SOUNDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._sounds = {}
		for name in allSoundNames():
			path = os.path.join(_SOUNDS_DIR, name + ".wav")
			if os.path.isfile(path):
				self._sounds[name] = path
		log.debug("Typing Sounds NVDA: %d sounds loaded" % len(self._sounds))

	def event_typedCharacter(self, obj, nextHandler, ch):
		try:
			name = soundNameFor(ch)
			path = self._sounds.get(name) if name else None
			if path:
				nvwave.playWaveFile(path)
		except Exception:
			log.debugWarning("Typing Sounds NVDA: could not play sound", exc_info=True)
		nextHandler()
