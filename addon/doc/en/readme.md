# Typing Sounds NVDA

* Author: Muhammed Musthafa RV Edappal
* Homepage: [https://github.com/muhammedmusthafarvedappal](https://github.com/muhammedmusthafarvedappal)
* NVDA compatibility: 2023.1 to 2026.1

Typing Sounds NVDA plays a short, distinct audio cue for every character you type.
It works immediately after installation (once NVDA restarts). There is no settings panel and nothing to configure.
NVDA's normal typing echo is not changed.

## Sounds

* Lowercase letters a to z: each letter has its own pitch, rising from a to z.
  Consonants sound like a plucked string, vowels (a, e, i, o, u) like a soft marimba.
* Capital letters A to Z: the same letter a little higher, with a quick double pluck so capitals are easy to recognise.
* Digits 0 to 9: short glass bell tones, each with its own pitch.
* Symbols: each of the 32 keyboard symbols (! " # $ % & ' ( ) * + , - . / : ; < = > ? @ [ \ ] ^ _ ` { | } ~)
  has its own short tap: wood blocks, metal ticks, filtered taps and soft drum hits.
* Space: soft thock. Enter: clunk with a small ding. Backspace: short downward swish. Tab: double wood tick.
* Other characters, such as Malayalam, Tamil, Arabic or accented letters: 16 kalimba-like tones spread across the characters.

All sounds are short (about 50 to 165 milliseconds), so fast typing stays comfortable.
They are WAV files in `globalPlugins/typingSoundsNVDA/sounds` and can be replaced with your own WAV files of the same names.

## Building from source

1. Install Python 3.13, SCons and Markdown: `pip install scons markdown`
2. Optionally regenerate the sounds: `pip install numpy`, then `python tools/generateSounds.py`
3. Run `scons` in the source folder. The package `typingSoundsNVDA-1.0.0.nvda-addon` is created.

## Changes

### 1.0.0

* Initial release.
