# -*- coding: UTF-8 -*-
# Typing Sounds NVDA - character to sound file mapping.
# Copyright (C) 2026 Muhammed Musthafa RV Edappal
# This file is covered by the GNU General Public License version 2.
# This module has no NVDA dependencies so the sound generator can share it.

SYMBOL_NAMES = {
	"!": "exclamation", '"': "quote", "#": "hash", "$": "dollar", "%": "percent",
	"&": "ampersand", "'": "apostrophe", "(": "leftparen", ")": "rightparen",
	"*": "asterisk", "+": "plus", ",": "comma", "-": "minus", ".": "period",
	"/": "slash", ":": "colon", ";": "semicolon", "<": "less", "=": "equals",
	">": "greater", "?": "question", "@": "at", "[": "leftbracket",
	"\\": "backslash", "]": "rightbracket", "^": "caret", "_": "underscore",
	"`": "grave", "{": "leftbrace", "|": "bar", "}": "rightbrace", "~": "tilde",
}

SPECIAL_NAMES = {
	" ": "space",
	"\u00a0": "space",
	"\r": "enter",
	"\n": "enter",
	"\b": "backspace",
	"\t": "tab",
}

# Characters outside ASCII (Malayalam, Tamil, Arabic, accented letters, emoji...)
# are spread over this many distinct "other" sounds by code point.
OTHER_SOUND_COUNT = 16


def soundNameFor(ch):
	"""Return the sound file base name (without .wav) for a typed character, or None.
	Names never differ only by case, because Windows file names are case-insensitive."""
	if not ch:
		return None
	if ch in SPECIAL_NAMES:
		return SPECIAL_NAMES[ch]
	if "a" <= ch <= "z":
		return "letter_" + ch
	if "A" <= ch <= "Z":
		return "capital_" + ch.lower()
	if "0" <= ch <= "9":
		return "digit_" + ch
	if ch in SYMBOL_NAMES:
		return "symbol_" + SYMBOL_NAMES[ch]
	if ch < " " or ch == "\u007f":
		# Other control characters (e.g. Ctrl+Backspace in some apps) get no sound.
		return None
	return "other_%02d" % (ord(ch) % OTHER_SOUND_COUNT)


def allSoundNames():
	names = set(SPECIAL_NAMES.values())
	names.update("letter_" + c for c in "abcdefghijklmnopqrstuvwxyz")
	names.update("capital_" + c for c in "abcdefghijklmnopqrstuvwxyz")
	names.update("digit_" + c for c in "0123456789")
	names.update("symbol_" + n for n in SYMBOL_NAMES.values())
	names.update("other_%02d" % i for i in range(OTHER_SOUND_COUNT))
	return sorted(names)
