"""Generate the Typing Sounds NVDA cue files (44.1 kHz, 16-bit, mono WAV, 40-170 ms each).

Run:  python tools/generateSounds.py      (requires numpy)
Output: addon/globalPlugins/typingSoundsNVDA/sounds/*.wav

Sound families (no plain sine beeps):
  lowercase consonants  plucked string (Karplus-Strong), pitch rises a..z
  lowercase vowels      soft marimba, same pitch ladder
  capital letters       the letter's pitch a fifth higher, with a quick grace-note double pluck
  digits 0-9            short glass bell with inharmonic partials
  symbols               32 percussive taps (wood blocks, metal ticks, filtered noise, skin hits)
  space / enter / backspace / tab   soft thock / clunk + ding / downward swish / double tick
  other_00..15          kalimba tines for non-ASCII characters (Malayalam, Tamil, ...)
"""
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "addon" / "globalPlugins" / "typingSoundsNVDA"
sys.path.insert(0, str(PKG))
from charmap import SYMBOL_NAMES, OTHER_SOUND_COUNT  # noqa: E402

SR = 44100
OUT = PKG / "sounds"
rng = np.random.default_rng(2026)
LETTERS = "abcdefghijklmnopqrstuvwxyz"
VOWELS = set("aeiou")


def t(dur):
	return np.arange(int(SR * dur)) / SR


def env(x, attack=0.002, decay=30.0):
	return np.minimum(1, x / attack) * np.exp(-decay * x)


def bandnoise(n, lo, hi):
	spec = np.fft.rfft(rng.standard_normal(n))
	f = np.fft.rfftfreq(n, 1 / SR)
	spec[(f < lo) | (f > hi)] = 0
	out = np.fft.irfft(spec, n)
	return out / (np.max(np.abs(out)) + 1e-9)


def pluck(freq, dur=0.11, damp=0.996):
	n = int(SR * dur)
	period = max(2, int(SR / freq))
	buf = rng.uniform(-1, 1, period)
	out = np.empty(n)
	for i in range(n):
		j = i % period
		out[i] = buf[j]
		buf[j] = damp * 0.5 * (buf[j] + buf[(j + 1) % period])
	x = t(dur)
	return out * np.exp(-14 * x)


def marimba(freq, dur=0.11):
	x = t(dur)
	s = np.sin(2 * np.pi * freq * x) * env(x, 0.002, 28)
	s += 0.35 * np.sin(2 * np.pi * freq * 3.93 * x) * env(x, 0.001, 70)
	s += 0.15 * np.sin(2 * np.pi * freq * 9.2 * x) * env(x, 0.001, 140)
	return s


def glass(freq, dur=0.12):
	x = t(dur)
	s = np.zeros_like(x)
	for ratio, amp, dec in ((1, 1, 26), (2.76, 0.5, 40), (5.4, 0.3, 60), (8.93, 0.15, 90)):
		s += amp * np.sin(2 * np.pi * freq * ratio * x) * env(x, 0.001, dec)
	return s


def kalimba(freq, dur=0.12):
	x = t(dur)
	s = np.sin(2 * np.pi * freq * x) * env(x, 0.001, 22)
	s += 0.5 * np.sin(2 * np.pi * freq * 6.27 * x) * env(x, 0.0005, 120)
	s += 0.2 * bandnoise(len(x), 2000, 6000) * env(x, 0.0005, 400)
	return s


def woodblock(freq, dur=0.06):
	x = t(dur)
	s = np.sin(2 * np.pi * freq * x) * env(x, 0.0008, 60)
	s += 0.6 * np.sin(2 * np.pi * freq * 1.58 * x) * env(x, 0.0008, 90)
	s += 0.4 * bandnoise(len(x), freq, freq * 4) * env(x, 0.0005, 300)
	return s


def metaltick(freq, dur=0.06):
	x = t(dur)
	s = np.zeros_like(x)
	for ratio, amp in ((1, 1), (1.41, 0.7), (2.23, 0.5), (3.07, 0.3)):
		s += amp * np.sin(2 * np.pi * freq * ratio * x)
	return s * env(x, 0.0005, 75)


def noisetap(lo, hi, dur=0.05, decay=90):
	x = t(dur)
	return bandnoise(len(x), lo, hi) * env(x, 0.0005, decay)


def skin(freq, dur=0.08):
	x = t(dur)
	f = freq * (1 + 0.8 * np.exp(-60 * x))
	s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(x, 0.001, 40)
	return s + 0.3 * bandnoise(len(x), 500, 4000) * env(x, 0.0005, 200)


def mix(*parts):
	n = max(int(start * SR) + len(sig) for start, sig in parts)
	buf = np.zeros(n)
	for start, sig in parts:
		i = int(start * SR)
		buf[i:i + len(sig)] += sig
	return buf


def save(name, sig, peak=0.55):
	fade = min(len(sig) // 4, int(0.008 * SR))
	sig = sig.copy()
	sig[-fade:] *= np.linspace(1, 0, fade)
	sig = sig / (np.max(np.abs(sig)) + 1e-9) * peak
	OUT.mkdir(parents=True, exist_ok=True)
	with wave.open(str(OUT / (name + ".wav")), "wb") as w:
		w.setnchannels(1)
		w.setsampwidth(2)
		w.setframerate(SR)
		w.writeframes((sig * 32767).astype("<i2").tobytes())


def scale(base, count, steps=(2, 2, 1, 2, 2, 2, 1)):
	freqs, semis = [], 0
	for i in range(count):
		freqs.append(base * 2 ** (semis / 12))
		semis += steps[i % len(steps)]
	return freqs


def main():
	for old in OUT.glob("*.wav"):
		old.unlink()
	letterFreqs = scale(220.0, 26)  # A3 upwards, major scale
	for ch, f in zip(LETTERS, letterFreqs):
		low = marimba(f * 2) if ch in VOWELS else pluck(f)
		save("letter_" + ch, low)
		hi = f * 1.5
		cap = mix((0, 0.55 * (marimba(hi * 2, 0.05) if ch in VOWELS else pluck(hi * 2, 0.05))),
			(0.028, marimba(hi * 2) if ch in VOWELS else pluck(hi)))
		save("capital_" + ch, cap)

	for d, f in zip("0123456789", scale(880.0, 10, (2, 3, 2, 2, 3))):
		save("digit_" + d, glass(f))

	families = []
	for i, name in enumerate(SYMBOL_NAMES.values()):
		kind = i % 4
		k = i // 4
		if kind == 0:
			sig = woodblock(500 + 140 * k)
		elif kind == 1:
			sig = metaltick(1200 + 260 * k)
		elif kind == 2:
			lo = 700 + 600 * k
			sig = noisetap(lo, lo * 1.6, 0.05, 70 + 8 * k)
		else:
			sig = skin(110 + 35 * k)
		save("symbol_" + name, sig)
		families.append(name)

	x = t(0.09)
	space = 0.8 * np.sin(2 * np.pi * np.cumsum(170 * (1 + 0.5 * np.exp(-80 * x))) / SR) * env(x, 0.001, 45)
	space += 0.5 * bandnoise(len(x), 200, 1500) * env(x, 0.0008, 120)
	save("space", space, 0.5)

	enter = mix((0, woodblock(320, 0.08) + 0.6 * skin(90, 0.08)), (0.045, 0.7 * glass(1318.5, 0.12)))
	save("enter", enter, 0.6)

	x = t(0.085)
	sweep = bandnoise(len(x), 400, 7000)
	f = 3200 * np.exp(-25 * x) + 300
	sweep *= 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)
	backspace = sweep * env(x, 0.004, 35) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR) * env(x, 0.002, 40)
	save("backspace", backspace, 0.5)

	tab = mix((0, woodblock(900, 0.04)), (0.05, woodblock(1200, 0.05)))
	save("tab", tab, 0.5)

	for i, f in enumerate(scale(392.0, OTHER_SOUND_COUNT, (2, 3, 2, 2, 3))):
		save("other_%02d" % i, kalimba(f))

	print(len(list(OUT.glob("*.wav"))), "sounds written to", OUT)


if __name__ == "__main__":
	main()
