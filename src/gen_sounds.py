# -*- coding: utf-8 -*-
"""Sound effects of the resource pack, synthesised (no recordings): writes src/sounds/<name>.ogg (mono, Vorbis).

    python3 src/gen_sounds.py            (needs numpy, scipy and soundfile: pip install numpy scipy soundfile)

The .ogg files are kept in the repository, so building the packs does not need these modules. Each sound is
built from a few physical ingredients: filtered noise bursts (impacts, friction), damped modes (plastic or
metal parts ringing), pitch-falling sines (thumps), 100 Hz magnetostriction hum with harmonics, piezo beeps.
Loops (motor, conveyor, transformer) are periodic over 2 s and last 2.1 s: the datapack replays them every
40 ticks and the 0.1 s fades overlap without a gap."""
import os, sys, zlib
import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfx import FILES

SR = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
PERIOD, XF = 2.0, 0.1          # loops: period and cross-fade


# ------------------------------------------------------------------ building blocks
def n_(d):
    return int(round(d * SR))


def tt(d):
    return np.arange(n_(d)) / SR


def filt(x, lo=None, hi=None, order=2):
    if lo and hi:
        sos = butter(order, [lo, hi], "bandpass", fs=SR, output="sos")
    elif lo:
        sos = butter(order, lo, "highpass", fs=SR, output="sos")
    else:
        sos = butter(order, hi, "lowpass", fs=SR, output="sos")
    return sosfilt(sos, x)


class Buf:
    def __init__(self, d):
        self.x = np.zeros(n_(d))

    def add(self, sig, t0=0.0, g=1.0):
        i = n_(t0)
        m = min(len(sig), len(self.x) - i)
        if m > 0:
            self.x[i:i + m] += g * sig[:m]
        return self


def env(d, attack=0.0003, tau=0.01):
    t = tt(d)
    return np.exp(-t / tau) * np.minimum(1, t / attack if attack else 1)


def click(rng, lo=1500, hi=9000, tau=0.002):
    """Impact: band-limited noise burst."""
    d = tau * 8
    return filt(rng.standard_normal(n_(d)), lo, hi) * env(d, 0.0002, tau)


def modes(rng, freqs, taus, amps, k=1.0):
    """Ringing of a part: damped sines (plastic: short, metal: long)."""
    d = max(taus) * 6
    t = tt(d)
    x = np.zeros_like(t)
    for f, tau, a in zip(freqs, taus, amps):
        x += a * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 2 * np.pi)) * np.exp(-t / tau)
    return x * np.minimum(1, t / 0.0003)


def thump(f0, f1, tau, glide=0.012):
    """Low knock: sine falling from f0 to f1."""
    d = tau * 6
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t / glide)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / tau) * np.minimum(1, t / 0.001)


def slide(rng, d, lo, hi):
    """Friction (lever, screw, key): noise under a smooth envelope."""
    return filt(rng.standard_normal(n_(d)), lo, hi) * np.hanning(n_(d))


def crackle(rng, d, rate, tau, lo=1500, hi=12000):
    """Arc crackling: random sparks, density and level falling with time."""
    x = np.zeros(n_(d))
    t = 0.0
    while True:
        t += rng.exponential(1 / rate) / max(0.15, np.exp(-t / (2 * tau)))
        if t >= d:
            return x
        c = click(rng, lo, hi, rng.uniform(0.0003, 0.0015)) * rng.uniform(0.2, 1.0) * np.exp(-t / tau)
        i = n_(t)
        m = min(len(c), len(x) - i)
        x[i:i + m] += c[:m]


def buzz(d, f=100, drive=3.0):
    """Mains buzz rich in harmonics (arc, coil)."""
    s = np.sin(2 * np.pi * f * tt(d))
    return np.tanh(drive * s) / np.tanh(drive)


def beep(f, d, h3=0.25, attack=0.003, release=0.01):
    """Piezo buzzer tone."""
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + h3 * np.sin(2 * np.pi * 3 * f * t)
    return s * np.minimum(1, t / attack) * np.clip((d - t) / release, 0, 1)


def bell(f, d, tau=0.35):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / tau) + 0.25 * np.sin(2 * np.pi * 2.01 * f * t) * np.exp(-t / (tau / 3))) \
        * np.minimum(1, t / 0.002)


def tones(d, parts):
    t = tt(d)
    return sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in parts)


def pnoise(rng, lo, hi, d=PERIOD + XF):
    """Noise periodic over PERIOD (for loops), band-limited in the frequency domain."""
    N = n_(PERIOD)
    X = np.fft.rfft(rng.standard_normal(N))
    f = np.fft.rfftfreq(N, 1 / SR)
    X *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    x = np.fft.irfft(X, N)
    x /= np.std(x)
    return np.tile(x, int(np.ceil(n_(d) / N)) + 1)[:n_(d)]


def loop(x):
    """Fade in / out over XF: replayed every PERIOD, the two copies add up to a steady sound."""
    k = n_(XF)
    x = x.copy()
    x[:k] *= np.linspace(0, 1, k)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def harm(f0, amps, rng):
    return [(f0 * (i + 1), a, rng.uniform(0, 2 * np.pi)) for i, a in enumerate(amps)]


# ------------------------------------------------------------------ mechanisms
def latch(rng, k=1.0, g=1.0, body=0.6, low=0.5):
    """Latch of a modular breaker: sharp click + plastic body + small knock."""
    return (Buf(0.2).add(click(rng, 1800, 10000, 0.0025), 0, g)
            .add(modes(rng, [1350, 2480, 3900, 5200], [0.018, 0.012, 0.008, 0.006], [0.5, 0.35, 0.25, 0.15], k), 0, body * g)
            .add(thump(260 * k, 140 * k, 0.02), 0, low * g).x)


def s_disj_on(rng):
    b = Buf(0.28).add(slide(rng, 0.035, 800, 4000), 0, 0.08)
    b.add(latch(rng, rng.uniform(0.97, 1.03)), 0.035)
    b.add(click(rng, 2500, 9000, 0.0015), 0.047, 0.35)
    return b.x


def s_disj_off(rng):
    b = Buf(0.25).add(slide(rng, 0.025, 1000, 5000), 0, 0.07)
    b.add(latch(rng, 1.12 * rng.uniform(0.97, 1.03), 0.85, 0.5, 0.3), 0.025)
    b.add(modes(rng, [3100], [0.03], [1.0]), 0.03, 0.08)
    return b.x


def s_disj_trip(rng):
    b = Buf(0.38).add(click(rng, 2500, 12000, 0.0018), 0, 1.2)
    b.add(latch(rng, 1.05, 1.0, 0.6, 0.7), 0.004)
    b.add(latch(rng, 0.9, 0.6, 0.5, 0.4), 0.018)                                  # lever hits its stop
    for t, g in ((0.05, 0.2), (0.075, 0.12), (0.092, 0.07)):                      # spring rattle
        b.add(click(rng, 3000, 10000, 0.0012), t, g)
    return b.x


def s_ddr_test(rng):
    b = Buf(0.5).add(click(rng, 2500, 8000, 0.0015), 0, 0.5).add(modes(rng, [2200], [0.01], [1.0]), 0, 0.2)
    b.add(s_disj_trip(rng), 0.07)
    return b.x


def clunk(rng, k=1.0, g=1.0):
    """Moulded-case breaker: heavy mechanism, metal parts ringing."""
    return (Buf(0.6).add(thump(150 * k, 70 * k, 0.06), 0, g)
            .add(click(rng, 800, 6000, 0.004), 0, 0.9 * g)
            .add(modes(rng, [420, 980, 1630, 2410, 3350], [0.12, 0.09, 0.07, 0.05, 0.04], [0.4, 0.35, 0.25, 0.2, 0.12], k), 0, 0.5 * g).x)


def s_tgbt_on(rng):
    b = Buf(0.75).add(slide(rng, 0.14, 300, 2500), 0, 0.12)
    for i in range(5):                                                            # charging the closing spring
        b.add(click(rng, 1500, 6000, 0.0015), 0.02 + 0.022 * i, 0.12 + 0.03 * i)
    b.add(clunk(rng), 0.15)
    return b.x


def s_tgbt_off(rng):
    b = Buf(0.6).add(slide(rng, 0.06, 300, 2500), 0, 0.1)
    b.add(clunk(rng, 0.9, 0.9), 0.06)
    return b.x


def s_tgbt_trip(rng):
    b = Buf(0.75).add(click(rng, 600, 9000, 0.006), 0, 1.3).add(thump(180, 60, 0.08), 0, 1.2)
    b.add(clunk(rng, 0.95, 0.8), 0.005)
    for t, g in ((0.09, 0.25), (0.13, 0.15), (0.16, 0.1), (0.185, 0.06)):
        b.add(click(rng, 1500, 8000, 0.002), t, g)
    return b.x


def s_verrou(rng):
    return (Buf(0.25).add(thump(200, 140, 0.02), 0, 0.7).add(click(rng, 800, 4000, 0.003), 0, 0.6)
            .add(modes(rng, [2350, 3720], [0.05, 0.04], [0.6, 0.4]), 0.01, 0.25).x)


def s_disj_hs(rng):
    b = Buf(1.1).add(click(rng, 500, 8000, 0.004), 0, 1.0)
    b.add(modes(rng, [900, 1700, 2900, 4100], [0.03, 0.02, 0.015, 0.01], [0.5, 0.4, 0.3, 0.2]), 0, 0.8)
    b.add(s_arc_fort(rng)[:n_(1.0)], 0.01, 0.8)
    return b.x


# ------------------------------------------------------------------ control devices
def s_contacteur_on(rng):
    b = Buf(0.45).add(thump(220, 110, 0.025), 0, 1.0).add(click(rng, 1200, 7000, 0.003), 0, 0.9)
    b.add(modes(rng, [780, 1450, 2600], [0.03, 0.02, 0.012], [0.5, 0.35, 0.2], rng.uniform(0.97, 1.03)), 0, 0.4)
    b.add(click(rng, 2000, 9000, 0.0012), 0.006, 0.3).add(click(rng, 2000, 9000, 0.0012), 0.011, 0.15)   # contact bounce
    h = sum(np.sin(2 * np.pi * 100 * k * tt(0.4)) / k ** 1.2 for k in range(1, 9))                      # AC coil hum
    b.add(h * (0.4 + 0.6 * np.exp(-tt(0.4) / 0.05)) * np.clip((0.4 - tt(0.4)) / 0.15, 0, 1), 0.004, 0.05)
    return b.x


def s_contacteur_off(rng):
    b = Buf(0.28).add(click(rng, 1500, 8000, 0.0025), 0, 0.8).add(thump(260, 150, 0.015), 0, 0.5)
    b.add(modes(rng, [900, 1700], [0.02, 0.015], [0.5, 0.35], rng.uniform(0.97, 1.03)), 0, 0.3)
    b.add(click(rng, 2500, 9000, 0.001), 0.03, 0.15).add(click(rng, 2500, 9000, 0.001), 0.05, 0.08)
    return b.x


def s_relais(rng):
    k = rng.uniform(0.95, 1.05)
    return (Buf(0.09).add(click(rng, 3000, 12000, 0.001), 0, 1.0)
            .add(modes(rng, [4200, 6100], [0.004, 0.003], [0.5, 0.3], k), 0, 0.3)
            .add(click(rng, 3000, 12000, 0.0008), 0.004, 0.4).x)


def s_bouton_on(rng):
    k = rng.uniform(0.97, 1.03)
    return (Buf(0.13).add(click(rng, 1200, 6000, 0.002), 0, 0.8)
            .add(modes(rng, [1100, 1900, 2900], [0.012, 0.009, 0.006], [0.5, 0.35, 0.2], k), 0, 0.45)
            .add(thump(400, 250, 0.01), 0, 0.25).x)


def s_bouton_off(rng):
    k = 1.15 * rng.uniform(0.97, 1.03)
    return (Buf(0.11).add(click(rng, 1800, 8000, 0.0015), 0, 0.6)
            .add(modes(rng, [1100, 1900, 2900], [0.01, 0.008, 0.005], [0.5, 0.35, 0.2], k), 0, 0.35).x)


def s_au_frappe(rng):
    b = Buf(0.3).add(thump(180, 90, 0.03), 0, 1.0).add(filt(rng.standard_normal(n_(0.06)), hi=3000) * env(0.06, 0.0005, 0.01), 0, 0.6)
    b.add(click(rng, 2000, 9000, 0.0018), 0.02, 0.7).add(modes(rng, [1500, 2600], [0.015, 0.01], [0.5, 0.35]), 0.02, 0.4)
    return b.x


def s_au_rearm(rng):
    b = Buf(0.32).add(slide(rng, 0.08, 1000, 5000), 0, 0.2)
    b.add(click(rng, 1500, 8000, 0.002), 0.08, 0.6).add(thump(300, 200, 0.02), 0.085, 0.5)
    b.add(modes(rng, [1300, 2300], [0.02, 0.012], [0.5, 0.3]), 0.085, 0.35)
    return b.x


def s_commutateur(rng):
    k = rng.uniform(0.96, 1.04)
    b = Buf(0.16).add(slide(rng, 0.03, 1200, 5000), 0, 0.15)
    b.add(click(rng, 1500, 9000, 0.0018), 0.03, 0.8).add(modes(rng, [1700, 3100], [0.01, 0.006], [0.5, 0.3], k), 0.03, 0.4)
    b.add(click(rng, 2500, 9000, 0.001), 0.045, 0.3)
    return b.x


def s_api_runstop(rng):
    return (Buf(0.26).add(click(rng, 2000, 9000, 0.0015), 0, 0.7).add(modes(rng, [2400, 3900], [0.008, 0.005], [0.5, 0.3]), 0, 0.3)
            .add(beep(2000, 0.06), 0.07, 0.35).x)


def s_api_demarrage(rng):
    return Buf(0.3).add(beep(1600, 0.07), 0, 0.4).add(beep(2400, 0.07), 0.1, 0.4).add(relay_tick(rng), 0, 0.3).x


def relay_tick(rng):
    return click(rng, 3000, 12000, 0.0008)


def s_transfert(rng):
    b = Buf(0.95)
    for i in range(26):
        b.add(beep(rng.choice([1200, 1600, 2000, 2400]), 0.022, 0.1, 0.001, 0.002), 0.02 + 0.024 * i, 0.3)
    b.add(beep(2400, 0.06), 0.72, 0.5).add(beep(2400, 0.06), 0.82, 0.5)
    return b.x


def s_clavier(rng):
    k = rng.uniform(0.9, 1.1)
    return (Buf(0.07).add(click(rng, 1500, 7000, 0.0015), 0, 0.8).add(thump(500 * k, 300 * k, 0.006), 0, 0.3)
            .add(modes(rng, [1800], [0.006], [1.0], k), 0, 0.2).x)


# ------------------------------------------------------------------ loads
def s_moteur_marche(rng):
    d = PERIOD + XF
    t = tt(d)
    x = tones(d, harm(100, [0.5, 0.22, 0.12, 0.05], rng))                       # magnetostriction 2 x 50 Hz
    x += tones(d, [(650, 0.06, 0), (750, 0.04, 1.0), (216, 0.05, 2.0)])          # slot harmonics, fan blades
    x += 0.35 * pnoise(rng, 250, 2500) * (1 + 0.12 * np.sin(2 * np.pi * 24 * t))  # fan air, 24 rev/s
    x += 0.03 * pnoise(rng, 4000, 9000)                                          # bearings
    return loop(x)


def ramp_motor(rng, d, speed, hum):
    """Motor with a speed profile speed(t) in 0..1 and a mains hum level hum(t)."""
    t = tt(d)
    s = speed(t)
    ph = lambda f: 2 * np.pi * np.cumsum(f * s) / SR
    x = hum(t) * (0.5 * np.sin(2 * np.pi * 100 * t) + 0.22 * np.sin(2 * np.pi * 200 * t) + 0.12 * np.sin(2 * np.pi * 300 * t))
    x += s * (0.06 * np.sin(ph(650)) + 0.04 * np.sin(ph(750)) + 0.05 * np.sin(ph(216)))
    x += 0.35 * s ** 1.5 * filt(rng.standard_normal(len(t)), 250, 2500) / 0.35
    return x


def s_moteur_demarrage(rng):
    d = 1.4
    x = ramp_motor(rng, d, lambda t: 1 - np.exp(-t / 0.35), lambda t: 0.9 + 1.2 * np.exp(-t / 0.25))
    x = Buf(d).add(x).add(thump(80, 50, 0.08), 0, 0.6).x
    x[-n_(0.15):] *= np.linspace(1, 0, n_(0.15))
    return x


def s_moteur_arret(rng):
    d = 2.0
    x = ramp_motor(rng, d, lambda t: np.exp(-t / 0.6), lambda t: np.exp(-t / 0.03))
    x[-n_(0.2):] *= np.linspace(1, 0, n_(0.2))
    return x


def s_convoyeur(rng):
    d = PERIOD + XF
    x = tones(d, harm(100, [0.3, 0.12], rng)) + tones(d, [(480, 0.05, 0), (960, 0.02, 0.5)])  # gear motor, worm gear
    x += 0.15 * pnoise(rng, 150, 1500)                                                          # belt friction
    b = Buf(d)
    for i in range(int(d / 0.25) + 1):                                                          # rollers
        r = np.random.default_rng(1000 + i % 8)                                                 # same knocks each period
        b.add(thump(180, 120, 0.015), 0.25 * i, 0.25).add(click(r, 800, 3000, 0.003), 0.25 * i, 0.15)
    return loop(x + b.x)


def s_moteur_bloque(rng):
    """Locked rotor: no fan, no slot harmonics, a heavy and distorted magnetic hum that throbs."""
    d = PERIOD + XF
    t = tt(d)
    x = tones(d, harm(100, [1.0, 0.75, 0.55, 0.4, 0.25, 0.18, 0.1], rng)) * (1 + 0.25 * np.sin(2 * np.pi * 1.5 * t))
    x = np.tanh(1.8 * x) + 0.25 * tones(d, [(50, 1.0, 0), (150, 0.5, 1.0)])
    x += 0.12 * pnoise(rng, 60, 400)
    return loop(x)


def s_moteur_grille(rng):
    """Burnt winding: sizzling arc, crackles, hiss of the smoke."""
    d = 2.6
    b = Buf(d).add(s_arc_petit(rng), 0, 0.9)
    b.add(crackle(rng, 2.2, 160, 0.6), 0.1, 0.8)
    b.add(filt(rng.standard_normal(n_(2.4)), 3000, 12000) * env(2.4, 0.2, 0.9), 0.15, 0.25)
    b.add(buzz(1.0, 100, 5) * np.exp(-tt(1.0) / 0.3), 0.05, 0.3)
    x = b.x
    x[-n_(0.3):] *= np.linspace(1, 0, n_(0.3))
    return x


def s_variateur(rng):
    """Variable speed drive: PWM carrier whine (4 kHz and side bands), motor hum, cooling fan."""
    d = PERIOD + XF
    x = tones(d, [(4000, 0.5, 0), (3900, 0.18, 1.0), (4100, 0.18, 2.0), (8000, 0.08, 0.5), (2000, 0.05, 1.5)])
    x += tones(d, harm(100, [0.35, 0.15, 0.08], rng))
    x += 0.25 * pnoise(rng, 300, 3000)
    return loop(x)


def s_progressif(rng):
    """Soft starter: thyristors cut the sine wave, harsh 100 Hz buzz with many harmonics."""
    d = PERIOD + XF
    x = buzz(d, 100, 7) * 0.6 + tones(d, harm(300, [0.3, 0.15, 0.1], rng))
    x += 0.15 * pnoise(rng, 1000, 6000)
    return loop(x)


def s_borne_debut(rng):
    b = Buf(1.05)
    for i, f in enumerate((1046.5, 1318.5, 1568.0)):
        b.add(bell(f, 0.6), 0.12 * i, 0.35)
    b.add(s_contacteur_on(rng)[:n_(0.3)], 0.55, 0.45)
    return b.x


def s_borne_fin(rng):
    b = Buf(0.95)
    for i, f in enumerate((1568.0, 1318.5, 1046.5)):
        b.add(bell(f, 0.55), 0.12 * i, 0.35)
    b.add(s_contacteur_off(rng), 0.5, 0.45)
    return b.x


# ------------------------------------------------------------------ network
def s_transfo(rng):
    x = tones(PERIOD + XF, harm(100, [1.0, 0.45, 0.3, 0.14, 0.08, 0.06, 0.0, 0.03], rng))
    x += 0.02 * pnoise(rng, 80, 600)
    return loop(x)


def s_poste(rng):
    x = tones(PERIOD + XF, harm(100, [1.0, 0.5, 0.35, 0.2, 0.12, 0.1, 0.05, 0.04, 0.03], rng))
    x += 0.3 * pnoise(rng, 200, 3000)                                            # cooling fans
    return loop(x)


def s_hta(rng):
    b = Buf(1.3).add(slide(rng, 0.3, 300, 3000), 0, 0.12)
    for i in range(8):                                                            # charging the operating spring
        b.add(click(rng, 1500, 7000, 0.002), 0.02 + 0.035 * i, 0.15 + 0.02 * i)
    b.add(thump(95, 45, 0.12), 0.35, 1.3).add(click(rng, 400, 6000, 0.006), 0.35, 1.0)
    b.add(modes(rng, [180, 430, 760, 1210, 1830], [0.35, 0.25, 0.2, 0.15, 0.1], [0.5, 0.45, 0.3, 0.2, 0.12]), 0.35, 0.6)
    for t, g in ((0.47, 0.2), (0.52, 0.12)):
        b.add(click(rng, 1000, 6000, 0.003), t, g)
    return b.x


def s_mise_sous_tension(rng):
    d = 1.2
    t = tt(d)
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((100, 1.0), (200, 0.5), (300, 0.3), (400, 0.15)))
    x *= np.minimum(1, t / 0.015) * (0.25 + 0.75 * np.exp(-t / 0.25))
    x = Buf(d).add(x).add(thump(60, 40, 0.2), 0, 0.5).x
    x[-n_(0.3):] *= np.linspace(1, 0, n_(0.3))
    return x


def s_fusibles(rng):
    b = Buf(1.3).add(s_arc_fort(rng)[:n_(1.3)], 0, 0.9)
    b.add(thump(400, 200, 0.02), 0.02, 0.6).add(modes(rng, [1800, 2700], [0.1, 0.08], [0.5, 0.4]), 0.02, 0.3)
    return b.x


# ------------------------------------------------------------------ faults
def s_arc_petit(rng):
    d = 0.6
    b = Buf(d).add(thump(250, 70, 0.04), 0, 0.9)
    b.add(filt(rng.standard_normal(n_(0.08)), 800, 12000) * env(0.08, 0.0003, 0.012), 0, 1.0)
    b.add(buzz(0.25, 100, 4) * np.exp(-tt(0.25) / 0.06), 0, 0.35)
    b.add(crackle(rng, 0.5, 400, 0.08), 0.005, 0.6)
    b.add(filt(rng.standard_normal(n_(0.5)), 3000, 14000) * np.exp(-tt(0.5) / 0.15), 0, 0.12)
    return b.x


def s_arc_fort(rng):
    d = 1.6
    b = Buf(d).add(filt(rng.standard_normal(n_(0.4)), 60, 6000) * env(0.4, 0.0005, 0.05), 0, 1.2)
    b.add(thump(140, 35, 0.15), 0, 1.3)
    b.add(buzz(0.15, 100, 6) * np.exp(-tt(0.15) / 0.05), 0, 0.6)
    b.add(crackle(rng, 1.2, 900, 0.25), 0.005, 0.7)
    b.add(filt(rng.standard_normal(n_(1.5)), 2500, 15000) * np.exp(-tt(1.5) / 0.4), 0, 0.2)
    b.add(filt(rng.standard_normal(n_(1.5)), 40, 300) * env(1.5, 0.01, 0.35), 0, 0.4)  # rumble
    x = b.x
    x[-n_(0.2):] *= np.linspace(1, 0, n_(0.2))
    return x


def s_etincelle(rng):
    return (Buf(0.36).add(crackle(rng, 0.3, 250, 0.07), 0, 1.0)
            .add(buzz(0.15, 100, 3) * np.exp(-tt(0.15) / 0.04), 0, 0.2).add(thump(300, 150, 0.01), 0, 0.2).x)


def s_choc(rng):
    d = 0.7
    t = tt(d)
    e = np.minimum(1, t / 0.005) * np.clip((d - t) / 0.2, 0, 1)
    base = filt(np.tanh(4 * np.sin(2 * np.pi * 50 * t)), hi=3000)
    sparks = filt(rng.standard_normal(len(t)), 1000, 8000) * np.abs(np.sin(2 * np.pi * 50 * t)) ** 4
    return (0.6 * base + 0.5 * sparks) * e


def s_cpi_alarme(rng):
    b = Buf(0.62)
    for i in range(3):
        b.add(beep(2600, 0.12, 0.2), 0.2 * i)
    return b.x


def s_cpi_ack(rng):
    return Buf(0.22).add(s_bouton_on(rng), 0, 0.6).add(beep(1800, 0.08), 0.04, 0.5).x


def s_cpi_test(rng):
    return Buf(0.45).add(beep(1500, 0.15), 0, 0.6).add(beep(2500, 0.15), 0.2, 0.6).x


# ------------------------------------------------------------------ tools
def s_vat_presence(rng):
    b = Buf(0.56)
    for i in range(4):
        b.add(beep(3200, 0.07, 0.35), 0.125 * i)
    return b.x


def s_vat_absence(rng):
    return Buf(0.15).add(beep(1200, 0.07, 0.1), 0, 0.6).x


def s_vat_ht(rng):
    d = 0.9
    t = tt(d)
    f = np.where((t * 12).astype(int) % 2 == 0, 3800, 4600)                     # two-tone warble
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return (s + 0.3 * np.sign(s) * np.abs(s) ** 3) * np.minimum(1, t / 0.003) * np.clip((d - t) / 0.02, 0, 1)


def s_multimetre(rng):
    return (Buf(0.25).add(click(rng, 2000, 9000, 0.0015), 0, 0.7)
            .add(modes(rng, [2400, 3900], [0.008, 0.005], [0.5, 0.3]), 0, 0.3)
            .add(beep(4000, 0.06, 0.2), 0.09, 0.45).x)


def s_pince(rng):
    b = Buf(0.3).add(slide(rng, 0.06, 1200, 5000), 0, 0.2)
    b.add(click(rng, 1500, 9000, 0.0015), 0.08, 0.9).add(modes(rng, [1900, 3300], [0.012, 0.008], [0.5, 0.35]), 0.08, 0.35)
    b.add(thump(350, 220, 0.01), 0.08, 0.3)
    return b.x


def shackle(rng):
    return modes(rng, [2350, 3720, 5450, 7100], [0.06, 0.05, 0.035, 0.02], [0.5, 0.4, 0.3, 0.2])


def s_cadenas_pose(rng):
    b = Buf(0.32).add(slide(rng, 0.03, 2000, 8000), 0, 0.15)
    b.add(click(rng, 2500, 12000, 0.0012), 0.035, 1.0).add(shackle(rng), 0.035, 0.45)
    b.add(click(rng, 2500, 12000, 0.001), 0.05, 0.4)
    return b.x


def s_cadenas_retrait(rng):
    b = Buf(0.42).add(slide(rng, 0.08, 3000, 9000), 0, 0.2)
    b.add(click(rng, 2000, 9000, 0.0012), 0.1, 0.6).add(modes(rng, [3100, 4700], [0.01, 0.007], [0.5, 0.3]), 0.1, 0.2)
    b.add(thump(500, 300, 0.01), 0.15, 0.4).add(shackle(rng), 0.15, 0.4).add(click(rng, 2000, 10000, 0.0015), 0.15, 0.5)
    return b.x


def s_tournevis(rng):
    b = Buf(0.36)
    for i in range(3):
        t0 = 0.11 * i
        b.add(slide(rng, 0.06, 1500, 6000), t0, 0.25 * rng.uniform(0.8, 1.2))
        b.add(click(rng, 3000, 10000, 0.0008), t0 + 0.06, 0.4 * rng.uniform(0.8, 1.2))
    return b.x


def s_pose(rng):
    b = Buf(0.4).add(slide(rng, 0.04, 800, 4000), 0, 0.15)
    b.add(click(rng, 1200, 8000, 0.002), 0.045, 0.9)
    b.add(modes(rng, [1300, 2400, 3600], [0.015, 0.01, 0.007], [0.5, 0.35, 0.2]), 0.045, 0.4).add(thump(300, 160, 0.015), 0.045, 0.4)
    for t0 in (0.16, 0.2, 0.24):
        b.add(slide(rng, 0.03, 2000, 7000), t0 - 0.03, 0.1).add(click(rng, 2500, 9000, 0.001), t0, 0.3)
    return b.x


def s_demontage(rng):
    b = Buf(0.4)
    for t0, g in ((0.03, 0.3), (0.07, 0.25), (0.11, 0.2)):
        b.add(slide(rng, 0.03, 2000, 7000), t0 - 0.03, 0.1).add(click(rng, 2500, 9000, 0.001), t0, g)
    b.add(thump(260, 180, 0.012), 0.2, 0.5).add(click(rng, 1000, 7000, 0.0025), 0.2, 0.7)
    b.add(modes(rng, [1100, 2000], [0.012, 0.009], [0.5, 0.35]), 0.2, 0.35)
    return b.x


# ------------------------------------------------------------------ MV switchgear (1.3)
def s_omt(rng):
    """Motor-operated switch (remote control): the gear motor charges the spring, then the switch snaps."""
    d = 0.85
    t = tt(d)
    f = 140 + 130 * np.minimum(1, t / 0.2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(a * np.sin(k * ph) for k, a in ((1, 1.0), (2, 0.55), (3, 0.35), (5, 0.2), (7, 0.1)))
    x = x + 0.35 * filt(rng.standard_normal(len(t)), 900, 5000)
    x = x * np.minimum(1, t / 0.03) * np.clip((d - t) / 0.06, 0, 1)
    b = Buf(d + 1.25).add(filt(x, lo=70), 0, 0.3)
    for i in range(int(d / 0.055)):                                              # gear train
        b.add(click(rng, 2500, 9000, 0.0008), 0.02 + 0.055 * i, 0.05)
    b.add(s_hta(rng), d - 0.32, 1.0)
    return b.x


def s_malt(rng):
    """Earthing switch: lever pulled, heavy spring-operated blades slam on the earth contacts."""
    b = Buf(0.9).add(slide(rng, 0.25, 250, 2500), 0, 0.15)
    b.add(thump(120, 50, 0.1), 0.26, 1.2).add(click(rng, 300, 5000, 0.008), 0.26, 1.0)
    b.add(modes(rng, [210, 520, 980, 1640], [0.3, 0.2, 0.15, 0.1], [0.6, 0.45, 0.3, 0.15]), 0.26, 0.5)
    b.add(click(rng, 1500, 7000, 0.003), 0.36, 0.25)
    return b.x


def s_acr_alarme(rng):
    """Control room alarm (SCADA): two alternating tones, twice."""
    b = Buf(1.25)
    for i, f in enumerate((880, 660, 880, 660)):
        b.add(beep(f, 0.26, 0.15, 0.01, 0.02), 0.3 * i, 0.8)
    return b.x


def s_acr_bip(rng):
    """Command accepted by the remote control system."""
    return Buf(0.35).add(beep(1320, 0.07, 0.1), 0, 0.6).add(beep(1760, 0.1, 0.1), 0.09, 0.6).x


# ------------------------------------------------------------------ hospital backup power (1.7)
# Diesel generating set: 6 cylinders, 4 strokes, 1500 rpm -> 12.5 cycles/s, 75 firing pulses/s (harmonics of 12.5 Hz,
# strongest at multiples of 75 Hz), combustion and injector clatter gated by the firing, radiator fan air.
ENGINE_H = ((1, 0.15), (2, 0.1), (3, 0.12), (4, 0.08), (6, 0.5), (12, 0.3), (18, 0.18), (24, 0.1), (30, 0.06))


def engine(rng, d, rpm, noise=None):
    """engine at a speed profile rpm (array); noise(lo, hi) gives the noise sources (periodic for the loop)"""
    noise = noise or (lambda lo, hi: filt(rng.standard_normal(n_(d)), lo, hi) / 0.3)
    f0 = rpm / 120.0
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = sum(a * np.sin(k * ph + rng.uniform(0, 2 * np.pi)) for k, a in ENGINE_H)
    x = x + 0.6 * noise(300, 3000) * (0.5 + 0.5 * np.cos(6 * ph)) ** 6
    x = x + 0.25 * noise(2500, 8000) * (0.5 + 0.5 * np.cos(6 * ph + 1.0)) ** 16
    return x + 0.25 * np.clip(rpm / 1500, 0, 1.1) * noise(150, 1500)


def s_ge_marche(rng):
    d = PERIOD + XF
    x = engine(rng, d, np.full(n_(d), 1500.0), lambda lo, hi: pnoise(rng, lo, hi))
    return loop(x + 0.02 * np.sin(2 * np.pi * 3200 * tt(d)))                   # turbocharger


def s_ge_demarrage(rng):
    """starter motor cranking (compressions), the engine fires and runs up to 1500 rpm"""
    d = 2.7
    t = tt(d)
    crank = t < 0.85
    st = buzz(d, 460, 2.0) * 0.25 + filt(rng.standard_normal(n_(d)), 1500, 6000) * 0.08
    st *= crank * (0.6 + 0.4 * (0.5 + 0.5 * np.cos(2 * np.pi * 4.5 * t)) ** 2) * np.minimum(1, t / 0.03)
    rpm = np.where(t < 0.8, 160 + 40 * np.sin(2 * np.pi * 4.5 * t), 1520 - 1360 * np.exp(-np.maximum(t - 0.8, 0) / 0.35))
    eng = engine(rng, d, rpm) * np.clip((t - 0.7) / 0.15, 0.15, 1) * np.clip(rpm / 1500, 0.2, 1)
    b = Buf(d).add(st + eng).add(click(rng, 800, 5000, 0.004), 0.0, 0.6)
    for k, tk in enumerate((0.8, 0.86, 0.93)):                                   # first firings: puffs
        b.add(thump(90, 50, 0.05), tk, 0.6 - 0.15 * k)
    x = b.x
    x[-n_(0.35):] *= np.linspace(1, 0, n_(0.35))
    return x


def s_ge_arret(rng):
    """fuel shut-off solenoid, the engine runs down"""
    d = 3.0
    t = tt(d)
    rpm = 1500 * np.exp(-t / 0.7)
    x = engine(rng, d, rpm) * np.clip(rpm / 1500, 0, 1) ** 0.6
    x = Buf(d).add(x).add(click(rng, 1500, 7000, 0.003), 0, 0.5).add(thump(70, 40, 0.15), 2.1, 0.3).x
    x[-n_(0.4):] *= np.linspace(1, 0, n_(0.4))
    return x


def s_ais_bascule(rng):
    """motorised changeover switch: geared motor charging the spring, release, main contacts closing"""
    b = Buf(1.1)
    t = tt(0.42)
    whine = np.sin(2 * np.pi * np.cumsum(220 + 160 * t / 0.42) / SR) * 0.3 + filt(rng.standard_normal(len(t)), 600, 4000) * 0.1
    b.add(whine * np.hanning(len(t)) ** 0.3, 0, 0.8)
    for i in range(6):                                                           # ratchet of the gear train
        b.add(click(rng, 2000, 8000, 0.0015), 0.04 + 0.06 * i, 0.12)
    b.add(thump(110, 50, 0.1), 0.45, 1.3).add(click(rng, 500, 7000, 0.005), 0.45, 1.0)
    b.add(modes(rng, [210, 520, 930, 1480, 2240], [0.3, 0.22, 0.16, 0.1, 0.07], [0.5, 0.4, 0.3, 0.18, 0.1]), 0.45, 0.55)
    b.add(click(rng, 1200, 6000, 0.003), 0.53, 0.35)
    return b.x


def s_asi_bip(rng):
    """UPS on battery: one beep of its buzzer"""
    return Buf(0.32).add(beep(2050, 0.24, 0.2), 0.02, 0.8).x


# ------------------------------------------------------------------ server racks (1.8)
# Server fans: many small fans (40 mm, ~12 000 rpm at full speed: blade tone ~1 kHz), broadband air rush, a few
# beating tones; at power-on every server runs its fans at full speed for the self-test, then slows them down.
def fans(rng, d, speed, noise=None):
    """speed: array 0..1 (1 = full speed); noise(lo, hi) as in engine()"""
    noise = noise or (lambda lo, hi: filt(rng.standard_normal(n_(d)), lo, hi) / 0.3)
    x = noise(400, 6000) * (0.25 + 0.75 * speed) * 0.5 + noise(120, 900) * 0.25 * speed
    for f0, a in ((780, 0.05), (830, 0.04), (905, 0.035), (1560, 0.02)):
        ph = 2 * np.pi * np.cumsum(f0 * (0.45 + 0.55 * speed)) / SR + rng.uniform(0, 2 * np.pi)
        x = x + a * np.sin(ph)
    return x * (0.35 + 0.65 * speed)


def s_baie_marche(rng):
    d = PERIOD + XF
    return loop(fans(rng, d, np.full(n_(d), 0.55), lambda lo, hi: pnoise(rng, lo, hi)))


def s_baie_demarrage(rng):
    """power-on: relay clicks of the power supplies, fans spin up to full speed, hold, then settle"""
    d = 6.0
    t = tt(d)
    sp = np.clip(t / 1.2, 0, 1) * np.where(t < 3.8, 1.0, 0.55 + 0.45 * np.exp(-(t - 3.8) / 0.6))
    x = fans(rng, d, sp)
    x[-n_(0.6):] *= np.linspace(1, 0, n_(0.6))
    b = Buf(d).add(x)
    for i in range(3):
        b.add(click(rng, 1500, 7000, 0.003), 0.02 + 0.07 * i, 0.5)
    return b.x


def s_baie_arret(rng):
    """power lost or servers shut down: the fans run down"""
    d = 2.6
    t = tt(d)
    x = fans(rng, d, 0.55 * np.exp(-t / 0.6))
    x[-n_(0.3):] *= np.linspace(1, 0, n_(0.3))
    return Buf(d).add(click(rng, 1500, 7000, 0.003), 0, 0.4).add(x).x


# ------------------------------------------------------------------ output
PEAK_DB = {"moteur_marche": -9, "convoyeur": -10, "moteur_bloque": -7, "variateur": -14, "progressif": -11, "moteur_grille": -3, "transfo": -9, "poste": -8, "moteur_demarrage": -5,
           "moteur_arret": -7, "mise_sous_tension": -4, "relais": -6, "clavier": -8, "vat_absence": -6,
           "transfert": -6, "cpi_alarme": -3, "vat_ht": -3, "vat_presence": -3, "choc": -4, "acr_alarme": -4, "acr_bip": -8, "omt": -2,
           "ge_marche": -6, "ge_demarrage": -3, "ge_arret": -5, "ais_bascule": -2, "asi_bip": -9,
           "baie_marche": -14, "baie_demarrage": -8, "baie_arret": -12}


def finish(name, x):
    x = filt(x, lo=25)                                                           # no DC / subsonic
    k = n_(0.004)
    x[-k:] *= np.linspace(1, 0, k)
    base = name.rsplit("_", 1)[0] if name[-1].isdigit() else name
    if base not in ("moteur_marche", "convoyeur", "transfo", "poste", "moteur_bloque", "variateur", "progressif", "ge_marche", "baie_marche"):
        x[:n_(0.0005)] *= np.linspace(0, 1, n_(0.0005))
    peak = 10 ** (PEAK_DB.get(base, -1) / 20)
    return (x / np.max(np.abs(x)) * peak).astype(np.float32)


def main():
    os.makedirs(OUT, exist_ok=True)
    total = 0
    names = sys.argv[1:] or FILES                                                # or only the ones given
    assert set(names) <= set(FILES), set(names) - set(FILES)
    for name in names:
        base = name.rsplit("_", 1)[0] if name[-1].isdigit() else name             # variants: name_1, name_2...
        rng = np.random.default_rng(zlib_seed(name))
        x = finish(name, globals()["s_" + base](rng))
        path = os.path.join(OUT, name + ".ogg")
        sf.write(path, x, SR, format="OGG", subtype="VORBIS")
        fix_serial(path, zlib_seed(name))
        total += os.path.getsize(path)
        print(f"{name:20s} {len(x) / SR:5.2f} s  {os.path.getsize(path) // 1024:3d} KiB")
    print(f"{len(names)} files, {total // 1024} KiB")


def zlib_seed(s):
    return zlib.crc32(s.encode())


def _ogg_crc_table():
    t = []
    for i in range(256):
        r = i << 24
        for _ in range(8):
            r = ((r << 1) ^ 0x04C11DB7) if r & 0x80000000 else r << 1
        t.append(r & 0xFFFFFFFF)
    return t


OGG_CRC = _ogg_crc_table()


def fix_serial(path, serial):
    """libsndfile draws a random Ogg stream serial number: set a fixed one (and the page checksums) so that the
    same sources always give the same files."""
    b = bytearray(open(path, "rb").read())
    i = 0
    while i < len(b):
        assert b[i:i + 4] == b"OggS", path
        nseg = b[i + 26]
        size = 27 + nseg + sum(b[i + 27:i + 27 + nseg])
        b[i + 14:i + 18] = serial.to_bytes(4, "little")
        b[i + 22:i + 26] = b"\0\0\0\0"
        crc = 0
        for x in b[i:i + size]:
            crc = ((crc << 8) & 0xFFFFFFFF) ^ OGG_CRC[((crc >> 24) ^ x) & 0xFF]
        b[i + 22:i + 26] = crc.to_bytes(4, "little")
        i += size
    open(path, "wb").write(bytes(b))


if __name__ == "__main__":
    main()
