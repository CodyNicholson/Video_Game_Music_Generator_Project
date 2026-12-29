#!/usr/bin/env python3
"""Sound effects built from the same math as the music: no samples, no third-party audio.

    sfx.py --out output/sfx                 render every effect
    sfx.py --out output/sfx --only Name     render some of them
    sfx.py --list                           print the names

Each effect is a function below, named exactly as the game names it. Renders are deterministic.
The report's numbers stand in for listening: it fails an effect that clips, is nearly silent,
starts or ends on a click, or (for loops) doesn't join up with itself.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import output  # noqa: E402
import synth  # noqa: E402

SR = 44100
TARGET_PEAK = 0.84
TWO_PI = 2.0 * np.pi
EFFECTS = {}
LOOPS = set()


def effect(function):
    EFFECTS[function.__name__] = function
    return function


def looping(function):
    LOOPS.add(function.__name__)
    return effect(function)


def clock(seconds):
    return np.arange(int(seconds * SR)) / SR


def rng_for(name):
    return np.random.default_rng(synth.stable_seed("sfx", name))


def white(n, rng):
    return rng.standard_normal(n) * 0.5


def low(signal, cutoff):
    return synth.lowpass(signal, cutoff, SR)


def high(signal, cutoff):
    return signal - low(signal, cutoff)


def band(signal, lower, upper):
    return high(low(signal, upper), lower)


def sweep(freq):
    """A sine following a frequency curve."""
    return np.sin(TWO_PI * np.cumsum(freq) / SR)


def decay(t, tau, start=0.0):
    return np.exp(-np.maximum(t - start, 0.0) / tau) * (t >= start)


def rise(t, seconds):
    return np.clip(t / max(seconds, 1e-4), 0.0, 1.0)


def swell(t, peak_at):
    """Rises to its peak, then falls away to the end of the clip."""
    end = t[-1]
    return np.where(t < peak_at, (t / peak_at) ** 2, ((end - t) / (end - peak_at)) ** 1.6)


def at(buffer, start_seconds, sound, gain=1.0):
    start = int(start_seconds * SR)
    end = min(start + len(sound), len(buffer))
    buffer[start:end] += sound[: end - start] * gain
    return buffer


def stereo(left, right=None):
    return np.stack((left, left if right is None else right), axis=1)


def wide(mono, rng, ms=9.0):
    """Widens a sound with a slightly delayed copy on one side."""
    lag = int(ms * SR / 1000)
    return stereo(mono, np.concatenate((np.zeros(lag), mono[:-lag])))


def metal(t, freqs, tau, gain=1.0):
    return gain * sum(np.sin(TWO_PI * f * t) * decay(t, tau * (1.0 - i * 0.09)) for i, f in enumerate(freqs)) / len(freqs)


def boom(t, rng, pitch=60.0, tau=0.3):
    """A short low thud, the weight under most impacts."""
    return sweep(pitch + pitch * 1.4 * np.exp(-t / 0.03)) * decay(t, tau)


def creak_wave(t, rng, pitch=95.0, speed=31.0):
    """Wood under strain: a stick-slip buzz whose rate wanders."""
    wander = pitch * (1.0 + 0.3 * np.sin(TWO_PI * 1.3 * t + rng.uniform(0, 6)) + 0.15 * np.sin(TWO_PI * 3.7 * t))
    phase = np.cumsum(wander) / SR
    saw = 2.0 * (phase % 1.0) - 1.0
    stick = 0.55 + 0.45 * np.sign(np.sin(TWO_PI * speed * t + 4.0 * np.sin(TWO_PI * 2.1 * t)))
    return band(saw * stick, 180.0, 2400.0)


# ---- Flight ----

@effect
def ShipRoll():
    """A hard sideways barrel roll: rushing air and timbers leaning over."""
    rng = rng_for("roll")
    t = clock(0.75)
    air = band(white(len(t), rng), 280.0, 3200.0) * swell(t, 0.3)
    timbers = creak_wave(t, rng, 80.0) * swell(t, 0.4) * 0.28
    pan = np.sin(np.pi * np.clip(t / 0.55, 0, 1)) * 0.75
    mono = air + timbers
    return stereo(mono * (1.0 - pan * 0.5), mono * (1.0 + pan * 0.5))


@effect
def BoostIgnite():
    """The engines opening up."""
    rng = rng_for("boost")
    t = clock(1.0)
    roar = low(white(len(t), rng), 900.0) * rise(t, 0.08) * decay(t, 0.42)
    whine = sweep(120.0 + 520.0 * np.clip(t / 0.5, 0, 1) ** 0.6) * rise(t, 0.05) * decay(t, 0.34) * 0.3
    thump = boom(t, rng, 48.0, 0.14)
    return wide(roar * 1.3 + whine + thump, rng)


@looping
def EngineLoop():
    """The steady thrum of lift engines, seamless and low, for the whole of a dogfight."""
    rng = rng_for("engine")
    seconds = 4.0
    t = clock(seconds)
    # Whole-number cycle counts over the loop mean every partial joins up exactly.
    wave = sum(gain * np.sin(TWO_PI * round(f * seconds) / seconds * t + rng.uniform(0, 6))
               for f, gain in ((46.0, 1.0), (47.0, 0.7), (92.0, 0.45), (138.0, 0.25), (184.0, 0.12), (231.0, 0.07)))
    flutter = 0.82 + 0.18 * np.sin(TWO_PI * 11.0 * t)
    spectrum = np.fft.rfft(rng.standard_normal(len(t)))
    freqs = np.fft.rfftfreq(len(t), 1.0 / SR)
    spectrum[(freqs < 90.0) | (freqs > 700.0)] = 0.0  # Filtering the whole circular buffer keeps the seam.
    rumble = np.fft.irfft(spectrum, len(t))
    rumble = rumble / np.max(np.abs(rumble)) * 0.32
    other = np.roll(rumble, len(t) // 3)
    return stereo(wave * flutter * 0.3 + rumble, wave * flutter * 0.3 + other)


@effect
def NearMiss():
    """A shot tearing past after a good dodge."""
    rng = rng_for("nearmiss")
    t = clock(0.42)
    whine = sweep(1900.0 * np.exp(-t / 0.32) + 220.0) * swell(t, 0.1) * 0.3
    air = band(white(len(t), rng), 900.0, 6500.0) * swell(t, 0.1) * 0.8
    pan = np.clip(t / 0.3, 0, 1) * 2.0 - 1.0
    mono = whine + air
    return stereo(mono * (1.0 - pan * 0.7), mono * (1.0 + pan * 0.7))


@effect
def ShotWhiz():
    """A round going wide somewhere close."""
    rng = rng_for("whiz")
    t = clock(0.28)
    return wide((band(white(len(t), rng), 1100.0, 5200.0) + sweep(1300.0 - 900.0 * t / t[-1]) * 0.12) * swell(t, 0.07), rng, 4.0)


@effect
def FlakBurst():
    """A sharp mid-air crack and the patter of shrapnel."""
    rng = rng_for("flak")
    t = clock(0.8)
    crack = band(white(len(t), rng), 500.0, 7000.0) * decay(t, 0.035)
    body = boom(t, rng, 95.0, 0.12) * 0.8
    patter = high(white(len(t), rng), 2500.0) * (rng.random(len(t)) > 0.994) * decay(t, 0.3, 0.06) * 6.0
    return wide(crack * 1.6 + body + low(patter, 9000.0) * 0.5, rng)


@effect
def MortarBurst():
    """A heavy shell going off in open air."""
    rng = rng_for("mortar")
    t = clock(1.1)
    blast = low(white(len(t), rng), 1400.0) * decay(t, 0.2)
    return wide(blast * 1.5 + boom(t, rng, 52.0, 0.34) * 1.1, rng)


@effect
def TimberBreak():
    """A floating wreck or rock outcrop shattering."""
    rng = rng_for("timber")
    t = clock(0.9)
    out = boom(t, rng, 80.0, 0.12) * 0.9
    for lag, gain in ((0.0, 1.0), (0.05, 0.7), (0.12, 0.6), (0.21, 0.4), (0.33, 0.25), (0.47, 0.15)):
        snap = band(white(len(t), rng), 500.0, 4200.0) * decay(t, 0.024, lag)
        out = out + snap * gain * 1.5
    return wide(out, rng)


@effect
def JellyPop():
    """A storm jellyfish bursting: a wet pop and a fizz of charge."""
    rng = rng_for("jelly")
    t = clock(0.6)
    pop = sweep(180.0 + 720.0 * (1.0 - np.exp(-t / 0.04))) * decay(t, 0.07)
    fizz = high(white(len(t), rng), 3400.0) * (0.5 + 0.5 * np.sign(np.sin(TWO_PI * 62.0 * t))) * decay(t, 0.2, 0.03)
    return wide(pop + fizz * 0.6, rng)


@effect
def Raked():
    """A broadside walking along a hull: a run of hits, each a little different."""
    rng = rng_for("raked")
    t = clock(0.85)
    out = np.zeros(len(t))
    for i, lag in enumerate((0.0, 0.07, 0.15, 0.22, 0.31, 0.38)):
        tail = t[: len(t) - int(lag * SR)]
        hit = low(white(len(tail), rng), 2400.0) * decay(tail, 0.06) * 1.4 + boom(tail, rng, 84.0 + i * 9.0, 0.09) * 0.7
        hit = hit + metal(tail, (640.0 + i * 70.0, 1130.0 + i * 50.0, 1830.0), 0.09, 0.45)
        at(out, lag, hit, 1.0 - i * 0.09)
    return wide(out, rng)


@effect
def WarHorn():
    """A long low war horn, for reinforcements and the start of a fight."""
    t = clock(2.3)
    env = rise(t, 0.2) * np.clip((t[-1] - t) / 0.7, 0, 1)
    pitch = 98.0 * 2.0 ** ((-70.0 * np.exp(-t / 0.2) + 8.0 * np.sin(TWO_PI * 4.6 * t) * rise(t - 0.8, 0.5)) / 1200.0)
    phase = np.cumsum(pitch) / SR
    tone = sum(np.sin(TWO_PI * n * phase) / n ** 0.8 for n in range(1, 13))
    second = sum(np.sin(TWO_PI * n * phase * 1.5) / n ** 0.9 for n in range(1, 9))
    return wide(low(tone + second * 0.5, 1700.0) * env, rng_for("horn"), 14.0)


@effect
def HornBlast():
    """The Sky Nautilus's HORN: a colossal shell-horn blast. A pressure wave thumps out first, then two deep brassy
    reeds a fifth apart bellow over a rumble of moving air, swelling and wavering before they die away."""
    rng = rng_for("hornblast")
    t = clock(1.9)
    env = rise(t, 0.06) * (0.75 + 0.25 * np.exp(-t / 0.25)) * np.clip((t[-1] - t) / 0.6, 0, 1)
    bend = 2.0 ** ((-120.0 * np.exp(-t / 0.08) + 12.0 * np.sin(TWO_PI * 5.2 * t) * rise(t - 0.4, 0.4)) / 1200.0)
    low_reed = np.cumsum(58.0 * bend) / SR
    high_reed = np.cumsum(87.0 * bend * 1.003) / SR
    brass = sum(np.sin(TWO_PI * n * low_reed) / n ** 0.6 for n in range(1, 17))
    brass += 0.7 * sum(np.sin(TWO_PI * n * high_reed) / n ** 0.7 for n in range(1, 13))
    brass = synth._body_filter(brass, ((380.0, 10.0, 0.5), (900.0, 7.0, 0.35)), SR)
    tone = low(brass, 2400.0) * env * 0.42
    air = low(white(len(t), rng), 260.0) * env * 1.6
    whoomp = boom(t, rng, 40.0, 0.35) * 1.6 + band(white(len(t), rng), 120.0, 1800.0) * decay(t, 0.12) * 1.2
    fade = np.clip((t[-1] - t) / 0.2, 0.0, 1.0)
    return wide((tone + air + whoomp) * fade, rng, 16.0)


@effect
def IceShatter():
    """A chunk of ice bursting on a hull and freezing it: a hard crack, a spray of glassy tinkles, and a cold hiss."""
    rng = rng_for("iceshatter")
    t = clock(1.0)
    crack = band(white(len(t), rng), 900.0, 7000.0) * decay(t, 0.025) * 2.2 + boom(t, rng, 120.0, 0.05) * 0.7
    tinkles = np.zeros(len(t))
    for _ in range(16):
        start = rng.uniform(0.01, 0.55)
        tail = t[: len(t) - int(start * SR)]
        base = rng.uniform(2200.0, 5200.0)
        at(tinkles, start, metal(tail, (base, base * 1.53, base * 2.31), rng.uniform(0.03, 0.08), 1.0), rng.uniform(0.15, 0.4))
    hiss = band(white(len(t), rng), 3000.0, 9000.0) * swell(t, 0.08) * 0.35
    fade = np.clip((t[-1] - t) / 0.15, 0.0, 1.0)
    return wide((crack + tinkles + hiss) * fade, rng, 7.0)


@effect
def TrainWhistle():
    """The Cloud-Train's torpedo leaving: a three-note steam whistle, breathy and bright, that bends up as the steam
    builds and dies away with a hiss."""
    rng = rng_for("trainwhistle")
    t = clock(1.1)
    env = rise(t, 0.05) * np.clip((t[-1] - t) / 0.35, 0, 1)
    bend = 2.0 ** ((-60.0 * np.exp(-t / 0.12) + 6.0 * np.sin(TWO_PI * 6.0 * t)) / 1200.0)
    chord = sum(g * np.sin(TWO_PI * np.cumsum(f * bend) / SR) for f, g in ((587.0, 0.5), (740.0, 0.42), (880.0, 0.36)))
    breath = band(white(len(t), rng), 500.0, 2400.0) * 0.32
    hiss = band(white(len(t), rng), 3000.0, 9000.0) * decay(t, 0.4, 0.6) * 0.25
    return wide((chord + breath) * env + hiss * np.clip((t[-1] - t) / 0.1, 0, 1), rng, 9.0)


@effect
def DangerSting():
    """A falling brass hit for bad news, in place of the bright sting."""
    t = clock(1.4)
    out = np.zeros(len(t))
    for midi, gain in ((48, 1.0), (51, 0.8), (54, 0.8), (60, 0.7)):
        f = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        pitch = f * 2.0 ** (-160.0 * np.clip(t - 0.35, 0, None) / 1200.0)
        phase = np.cumsum(pitch) / SR
        out += gain * sum(np.sin(TWO_PI * n * phase) / n for n in range(1, 11))
    return wide(low(out, 2600.0) * rise(t, 0.012) * decay(t, 0.5) * 0.45, rng_for("danger"), 12.0)


@effect
def HullCreak():
    """The hull groaning as the anchor crushes it against the bottom of the sky."""
    rng = rng_for("creak")
    t = clock(1.0)
    groan = creak_wave(t, rng, 58.0, 19.0) * swell(t, 0.35)
    rumble = low(white(len(t), rng), 170.0) * swell(t, 0.3) * 1.2
    return wide(groan + rumble, rng, 12.0)


@effect
def ShipFlyby():
    """Something large pulling away and leaving the fight."""
    rng = rng_for("flyby")
    t = clock(1.5)
    pitch = 150.0 * 2.0 ** (-(t / t[-1]) * 0.9)
    tone = sum(np.sin(TWO_PI * n * np.cumsum(pitch) / SR) / n for n in (1, 2, 3))
    air = band(white(len(t), rng), 200.0, 1600.0)
    env = swell(t, 0.4)
    pan = np.clip(t / t[-1], 0, 1) * 1.6 - 0.8
    mono = (tone * 0.34 + air) * env
    return stereo(mono * (1.0 - pan * 0.6), mono * (1.0 + pan * 0.6))


@effect
def GliderLaunch():
    """A catapult thunk and a light glider screaming away."""
    rng = rng_for("glider")
    t = clock(0.85)
    thunk = boom(t, rng, 120.0, 0.05) + metal(t, (900.0, 1500.0), 0.03, 0.5)
    scream = sweep(320.0 + 1500.0 * np.clip(t / 0.7, 0, 1) ** 1.3) * rise(t - 0.04, 0.1) * np.clip((t[-1] - t) / 0.45, 0, 1) * 0.2
    air = band(white(len(t), rng), 1000.0, 5200.0) * swell(t, 0.25) * 0.45
    return wide(thunk + scream + air, rng)


# ---- Hooks and grapples ----

@effect
def HookThrow():
    """A grappling line whirling out."""
    rng = rng_for("hookthrow")
    t = clock(0.5)
    whirl = 0.4 + 0.6 * np.abs(np.sin(np.pi * (9.0 * t + 8.0 * t * t)))
    return wide(band(white(len(t), rng), 500.0, 3400.0) * whirl * swell(t, 0.22), rng)


@effect
def HookLand():
    """Iron biting into timber."""
    rng = rng_for("hookland")
    t = clock(0.45)
    clank = metal(t, (1180.0, 1730.0, 2610.0, 3350.0), 0.09, 1.2)
    wood = band(white(len(t), rng), 300.0, 2600.0) * decay(t, 0.03)
    return wide(clank + wood * 1.6 + boom(t, rng, 130.0, 0.06) * 0.7, rng, 5.0)


@effect
def RopeSnap():
    """Grappling lines parting under load."""
    rng = rng_for("rope")
    t = clock(0.5)
    crack = high(white(len(t), rng), 1500.0) * decay(t, 0.012) * 2.2
    twang = sweep(420.0 * np.exp(-t / 0.2) + 110.0) * decay(t, 0.14) * 0.5
    lash = band(white(len(t), rng), 900.0, 4600.0) * decay(t, 0.04, 0.08)
    return wide(crack + twang + lash, rng, 4.0)


@effect
def ChainTaut():
    """A harpoon chain snapping tight between two ships."""
    rng = rng_for("chain")
    t = clock(0.9)
    out = boom(t, rng, 66.0, 0.18) * 1.1
    for i, lag in enumerate((0.0, 0.08, 0.15, 0.21, 0.26, 0.3, 0.34)):
        tail = t[: len(t) - int(lag * SR)]
        at(out, lag, metal(tail, (1420.0 + i * 90.0, 2230.0, 3170.0 - i * 60.0), 0.05, 0.8), 1.0 - i * 0.1)
    return wide(out, rng, 6.0)


@effect
def MissileLaunch():
    """A rocket lighting off and streaking away."""
    rng = rng_for("missile")
    t = clock(1.3)
    ignite = low(white(len(t), rng), 2000.0) * decay(t, 0.05) * 1.4 + boom(t, rng, 70.0, 0.1)
    roar = band(white(len(t), rng), 300.0, 5000.0) * rise(t, 0.05) * np.clip((t[-1] - t) / 0.9, 0, 1) ** 1.5 * 0.9
    howl = sweep(260.0 + 540.0 * t) * rise(t, 0.1) * np.clip((t[-1] - t) / 0.8, 0, 1) * 0.16
    return wide(ignite + roar + howl, rng)


@effect
def Overdrive():
    """A Lift-Core running past its limit: a rising electric surge."""
    rng = rng_for("overdrive")
    t = clock(1.2)
    pitch = 90.0 + 620.0 * np.clip(t / 0.75, 0, 1) ** 1.6
    phase = np.cumsum(pitch) / SR
    buzz = low(2.0 * (phase % 1.0) - 1.0, 3200.0) * rise(t, 0.04) * np.clip((t[-1] - t) / 0.5, 0, 1) * 0.42
    crackle = high(white(len(t), rng), 3000.0) * (rng.random(len(t)) > 0.97) * swell(t, 0.7) * 2.0
    return wide(buzz + low(crackle, 9000.0) * 0.5, rng)


@effect
def SignatureFire():
    """A ship's signature move going off: a charged thump and a bright rush."""
    rng = rng_for("signature")
    t = clock(1.0)
    charge = sweep(200.0 + 900.0 * np.clip(t / 0.22, 0, 1)) * rise(t, 0.03) * decay(t, 0.2, 0.2) * 0.35
    thump = boom(t - 0.0, rng, 60.0, 0.22)
    air = band(white(len(t), rng), 600.0, 7000.0) * swell(t, 0.2) * 0.7
    return wide(charge + thump + air, rng)


@effect
def Pickup():
    """Lift-Stone taken aboard: a bright crystalline shimmer."""
    t = clock(1.0)
    out = np.zeros(len(t))
    for i, midi in enumerate((76, 83, 88, 95)):
        tail = t[: len(t) - int(i * 0.06 * SR)]
        f = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        at(out, i * 0.06, (np.sin(TWO_PI * f * tail) + 0.4 * np.sin(TWO_PI * f * 2.76 * tail)) * decay(tail, 0.28), 0.8)
    return wide(out, rng_for("pickup"), 11.0)


@effect
def WhaleGulp():
    """The sky whale's jaws closing over the ship."""
    rng = rng_for("gulp")
    t = clock(2.2)
    bite = boom(t, rng, 42.0, 0.5) * 1.5
    crunch = band(white(len(t), rng), 240.0, 2400.0) * (0.3 + 0.7 * (rng.random(len(t)) > 0.97)) * decay(t, 0.2, 0.02)
    moan = sweep(80.0 - 34.0 * (t / t[-1])) * swell(t, 0.5) * 0.7
    swallow = sweep(55.0 + 26.0 * np.sin(TWO_PI * 1.7 * t)) * decay(t, 0.45, 0.9) * 0.5
    return wide(bite + crunch * 0.9 + moan + swallow, rng, 13.0)


# ---- Weather and warnings ----

@effect
def ThunderRumble():
    """Thunder building, the warning before lightning falls."""
    rng = rng_for("rumble")
    t = clock(1.6)
    rumble = low(white(len(t), rng), 190.0) * (0.6 + 0.4 * np.sin(TWO_PI * 5.0 * t + 1.0)) * swell(t, 0.9) * 2.6
    fizz = high(white(len(t), rng), 4200.0) * swell(t, 1.3) * 0.08
    return wide(rumble + fizz, rng, 14.0)


@effect
def LightningCrack():
    """A close strike: a split-second tear and the thunder behind it."""
    rng = rng_for("lightning")
    t = clock(1.7)
    tear = high(white(len(t), rng), 1800.0) * decay(t, 0.022) * 2.4
    second = high(white(len(t), rng), 1200.0) * decay(t, 0.018, 0.045) * 1.4
    thunder = low(white(len(t), rng), 240.0) * rise(t - 0.02, 0.05) * decay(t, 0.46) * 3.0
    return wide(tear + second + thunder + boom(t, rng, 44.0, 0.3), rng, 7.0)


@effect
def ThunderDistant():
    """Thunder a long way off, under deck fights in a storm."""
    rng = rng_for("distant")
    t = clock(2.4)
    return wide(low(white(len(t), rng), 150.0) * (0.55 + 0.45 * np.sin(TWO_PI * 3.1 * t)) * swell(t, 0.6) * 3.0, rng, 16.0)


@effect
def VolleyWarning():
    """A bosun's whistle from the enemy deck: they're about to fire."""
    rng = rng_for("volley")
    t = clock(0.55)
    pitch = np.where(t < 0.2, 1500.0 + 900.0 * t / 0.2, 2400.0)
    tone = sweep(pitch * 2.0 ** (10.0 * np.sin(TWO_PI * 24.0 * t) / 1200.0)) * rise(t, 0.015) * np.clip((t[-1] - t) / 0.1, 0, 1)
    return wide(tone * 0.55 + band(white(len(t), rng), 1500.0, 4200.0) * 0.05, rng, 6.0)


@effect
def HullAlarm():
    """The ship's bell, hammered: the hull is failing."""
    t = clock(1.5)
    out = np.zeros(len(t))
    for lag in (0.0, 0.26, 0.52, 0.78):
        tail = t[: len(t) - int(lag * SR)]
        at(out, lag, metal(tail, (880.0, 1391.0, 1978.0, 2640.0, 3487.0), 0.32, 1.5), 0.85)
    return wide(out, rng_for("alarm"), 8.0)


# ---- Deck fights ----

@effect
def Pistol():
    """A flintlock: lock click, flash and a sharp report."""
    rng = rng_for("pistol")
    t = clock(0.6)
    click = high(white(len(t), rng), 3500.0) * decay(t, 0.004) * 1.2
    report = band(white(len(t), rng), 420.0, 6800.0) * decay(t, 0.05, 0.012) * 2.0
    return wide(click + report + boom(t, rng, 120.0, 0.07), rng, 5.0)


@effect
def MagicCast():
    """Lift-Core energy thrown from the hand, a rising shimmer and a release."""
    rng = rng_for("magic")
    t = clock(0.8)
    out = np.zeros(len(t))
    for detune in (1.0, 1.007, 1.5, 2.01):
        out += sweep(detune * (300.0 + 1100.0 * np.clip(t / 0.3, 0, 1))) * rise(t, 0.05) * decay(t, 0.2, 0.25) * 0.26
    return wide(out + band(white(len(t), rng), 2600.0, 9000.0) * swell(t, 0.28) * 0.35, rng, 12.0)


@effect
def GuardUp():
    """Stance set and blade raised."""
    rng = rng_for("guard")
    t = clock(0.4)
    return wide(metal(t, (1540.0, 2310.0, 3120.0), 0.08, 0.9) + band(white(len(t), rng), 300.0, 1800.0) * decay(t, 0.05) * 1.2 + boom(t, rng, 110.0, 0.05) * 0.5, rng, 5.0)


@effect
def BladeClash():
    """Steel on steel, for parries and counters."""
    rng = rng_for("clash")
    t = clock(0.65)
    ring = metal(t, (2150.0, 3370.0, 4620.0, 5810.0), 0.17, 1.8)
    scrape = high(white(len(t), rng), 3000.0) * decay(t, 0.03) * 1.4
    return wide(ring + scrape, rng, 4.0)


@effect
def BodyFall():
    """A fighter hitting the deck."""
    rng = rng_for("fall")
    t = clock(0.55)
    out = boom(t, rng, 88.0, 0.08) + band(white(len(t), rng), 150.0, 900.0) * decay(t, 0.04) * 1.2
    second = t[: len(t) - int(0.14 * SR)]
    at(out, 0.14, boom(second, rng, 110.0, 0.05) + band(white(len(second), rng), 200.0, 1100.0) * decay(second, 0.025), 0.5)
    return wide(out, rng, 8.0)


@effect
def Burn():
    """Flames licking at someone."""
    rng = rng_for("burn")
    t = clock(0.7)
    sizzle = high(white(len(t), rng), 2600.0) * rise(t, 0.02) * decay(t, 0.22) * 0.8
    crackle = band(white(len(t), rng), 800.0, 5200.0) * (rng.random(len(t)) > 0.985) * decay(t, 0.3) * 5.0
    whoomp = low(white(len(t), rng), 420.0) * swell(t, 0.08) * 1.3
    return wide(sizzle + crackle + whoomp, rng, 7.0)


@effect
def StatusHit():
    """A status taking hold: a dark, wobbling pulse."""
    t = clock(0.55)
    pitch = 330.0 * 2.0 ** (-t / t[-1]) * 2.0 ** (40.0 * np.sin(TWO_PI * 13.0 * t) / 1200.0)
    return wide((sweep(pitch) + 0.4 * sweep(pitch * 1.49)) * rise(t, 0.02) * decay(t, 0.2) * 0.8, rng_for("status"), 9.0)


@effect
def Stunned():
    """Knocked senseless: ringing ears and a falling warble."""
    t = clock(0.85)
    wobble = 2.0 ** (90.0 * np.sin(TWO_PI * 8.0 * t) / 1200.0)
    tone = sweep(1250.0 * wobble) + 0.6 * sweep(1880.0 * wobble)
    return wide(tone * rise(t, 0.01) * decay(t, 0.3) * 0.5, rng_for("stun"), 10.0)


@effect
def BossRoar():
    """A boss enraged, a deep inhuman bellow with no words in it."""
    rng = rng_for("roar")
    t = clock(1.5)
    pitch = 76.0 + 34.0 * np.sin(np.pi * np.clip(t / t[-1], 0, 1)) + 4.0 * np.sin(TWO_PI * 17.0 * t)
    phase = np.cumsum(pitch) / SR
    throat = sum(np.sin(TWO_PI * n * phase) / n ** 0.7 for n in range(1, 21))
    throat = synth._body_filter(throat, ((520.0, 12.0, 0.6), (1120.0, 8.0, 0.5)), SR)
    growl = band(white(len(t), rng), 120.0, 1500.0) * (0.5 + 0.5 * np.sin(TWO_PI * 31.0 * t))
    env = rise(t, 0.09) * np.clip((t[-1] - t) / 0.6, 0, 1)
    return wide(low(throat * 0.5, 3000.0) * env + growl * env * 1.1, rng, 13.0)


@effect
def Revive():
    """A fallen crewmate back on deck: a warm rising swell."""
    t = clock(1.1)
    out = np.zeros(len(t))
    for i, midi in enumerate((60, 67, 72, 76, 79)):
        tail = t[: len(t) - int(i * 0.09 * SR)]
        f = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        at(out, i * 0.09, (np.sin(TWO_PI * f * tail) + 0.3 * np.sin(TWO_PI * f * 2.0 * tail)) * rise(tail, 0.03) * decay(tail, 0.34), 0.62)
    return wide(out, rng_for("revive"), 11.0)


@effect
def GrappleSwing():
    """The boarding party swinging across on lines and landing."""
    rng = rng_for("swing")
    t = clock(1.05)
    air = band(white(len(t), rng), 300.0, 2300.0) * swell(t, 0.5)
    rope = creak_wave(t, rng, 120.0, 27.0) * swell(t, 0.3) * 0.2
    out = air + rope
    landing = t[: len(t) - int(0.82 * SR)]
    at(out, 0.82, boom(landing, rng, 96.0, 0.07) + band(white(len(landing), rng), 180.0, 1000.0) * decay(landing, 0.035) * 1.3, 1.2)
    return wide(out, rng, 10.0)


@effect
def Plunder():
    """A chest thrown open on a pile of gold."""
    rng = rng_for("plunder")
    t = clock(1.2)
    out = band(white(len(t), rng), 240.0, 1800.0) * decay(t, 0.03) * 1.0 + boom(t, rng, 120.0, 0.05) * 0.6
    for lag in rng.uniform(0.04, 0.8, 26):
        tail = t[: len(t) - int(lag * SR)]
        f = rng.uniform(2800.0, 6400.0)
        at(out, lag, metal(tail, (f, f * 1.37, f * 1.81), 0.05, 0.9), rng.uniform(0.25, 0.7) * (1.0 - lag))
    return wide(out, rng, 7.0)


# ---- Menus and rewards ----

@effect
def CoinPurchase():
    """Coins counted out on a table."""
    rng = rng_for("coin")
    t = clock(0.42)
    out = np.zeros(len(t))
    for lag, f in ((0.0, 3350.0), (0.07, 4120.0), (0.13, 3680.0), (0.2, 4470.0)):
        tail = t[: len(t) - int(lag * SR)]
        at(out, lag, metal(tail, (f, f * 1.41, f * 2.03), 0.05, 1.3))
    return wide(out, rng, 5.0)


@effect
def AmmoLoad():
    """A breech slid shut on a new round."""
    rng = rng_for("ammo")
    t = clock(0.32)
    slide = band(white(len(t), rng), 700.0, 3800.0) * swell(t, 0.1) * 0.8
    tail = t[: len(t) - int(0.14 * SR)]
    out = slide.copy()
    at(out, 0.14, metal(tail, (980.0, 1620.0, 2440.0), 0.05, 1.3) + boom(tail, rng, 150.0, 0.03) * 0.5)
    return wide(out, rng, 4.0)


@effect
def LevelUp():
    """A rising brass-and-bell flourish for a crewmate reaching a new level."""
    t = clock(1.5)
    out = np.zeros(len(t))
    for i, midi in enumerate((67, 72, 76, 79, 84)):
        tail = t[: len(t) - int(i * 0.1 * SR)]
        f = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        brass = sum(np.sin(TWO_PI * n * f * tail) / n ** 1.2 for n in range(1, 8)) * rise(tail, 0.015) * decay(tail, 0.22)
        bell = (np.sin(TWO_PI * f * 2.0 * tail) + 0.35 * np.sin(TWO_PI * f * 5.4 * tail)) * decay(tail, 0.4) * 0.5
        at(out, i * 0.1, brass + bell, 0.46 if i < 4 else 0.7)
    return wide(out, rng_for("levelup"), 11.0)


# ---- Ship-specific dogfight weapons (Ransom_Skies_Unity_Project/docs/dogfight-weapons-plan.md) ----

def crackle(n, rng, density, lower=1800.0, upper=9000.0):
    """Sparse electric snaps: random clicks, filtered so they spit rather than tick."""
    clicks = (rng.random(n) < density) * rng.standard_normal(n) * 3.0
    return band(clicks, lower, upper)


def circular_noise(n, rng, lower, upper):
    """Noise filtered over the whole circular buffer, so a loop built from it joins up exactly (see EngineLoop)."""
    spectrum = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    spectrum[(freqs < lower) | (freqs > upper)] = 0.0
    noise = np.fft.irfft(spectrum, n)
    return noise / max(np.max(np.abs(noise)), 1e-9)


@looping
def GatlingLoop():
    """A rotary gun held down: a fast rattle of rounds over a spinning-barrel whine, seamless while it fires."""
    rng = rng_for("gatling")
    seconds, rounds = 1.0, 10
    t = clock(seconds)
    n = len(t)
    out = np.zeros(n)
    shot_t = clock(seconds / rounds * 1.6)
    for k in range(rounds):
        crack = band(white(len(shot_t), rng), 700.0, 5200.0) * decay(shot_t, 0.022) * 2.2
        thud = boom(shot_t, rng, 130.0 + rng.uniform(-8, 8), 0.035) * 0.9
        clink = metal(shot_t, (2100.0, 3350.0), 0.02, 0.5)
        shot = crack + thud + clink
        # Placed around the circle, so the last round's tail runs into the first.
        idx = (int(k * n / rounds) + np.arange(len(shot))) % n
        np.add.at(out, idx, shot)
    whine = sum(g * np.sin(TWO_PI * round(f * seconds) / seconds * t) for f, g in ((330.0, 0.12), (660.0, 0.06), (990.0, 0.03)))
    hiss = circular_noise(n, rng, 2500.0, 7000.0) * 0.08
    return wide(out + whine + hiss, rng, 6.0)


@looping
def SunbeamLoop():
    """A held beam of sunlight: a bright, shimmering chord with a hiss of heat, seamless while it burns."""
    rng = rng_for("sunbeam")
    seconds = 2.0
    t = clock(seconds)
    shimmer = 0.75 + 0.25 * np.sin(TWO_PI * 12.0 * t)  # 24 whole cycles over the loop.
    chord = sum(g * np.sin(TWO_PI * round(f * seconds) / seconds * t + rng.uniform(0, 6))
                for f, g in ((220.0, 0.5), (330.0, 0.38), (440.0, 0.32), (661.0, 0.2), (880.0, 0.14), (1320.0, 0.08)))
    heat = circular_noise(len(t), rng, 2000.0, 8000.0) * 0.22
    left = chord * shimmer + heat
    right = np.roll(chord, len(t) // 7) * shimmer + np.roll(heat, len(t) // 3)
    return stereo(left, right)


@looping
def FlameLoop():
    """The Inferno Forge's flamethrower held down: a roaring gush of burning fuel over a low rumble, with crackles
    spitting through it. Seamless while it pours."""
    rng = rng_for("flame")
    seconds = 1.5
    t = clock(seconds)
    n = len(t)
    roar = circular_noise(n, rng, 180.0, 2600.0) * 0.55
    hiss = circular_noise(n, rng, 2600.0, 7500.0) * 0.18
    surge = 0.8 + 0.2 * np.sin(TWO_PI * round(5.0 * seconds) / seconds * t)
    rumble = sum(g * np.sin(TWO_PI * round(f * seconds) / seconds * t + rng.uniform(0, 6)) for f, g in ((48.0, 0.35), (72.0, 0.2)))
    crackle = np.zeros(n)
    pop_t = clock(0.03)
    for _ in range(26):
        pop = band(white(len(pop_t), rng), 1500.0, 6000.0) * decay(pop_t, 0.006) * rng.uniform(0.4, 1.0)
        idx = (int(rng.uniform(0, n)) + np.arange(len(pop))) % n
        np.add.at(crackle, idx, pop)
    left = (roar + hiss) * surge + rumble + crackle * 0.6
    right = (np.roll(roar, n // 3) + np.roll(hiss, n // 5)) * surge + rumble + np.roll(crackle, n // 2) * 0.6
    return stereo(left, right)


@looping
def LocustSwarm():
    """The Golden Scarab's LOCUST swarm: a dozen wing-buzzes at slightly different pitches, each fluttering at its
    own rate, over a dry rustle of wings. Seamless while the swarm is in the air."""
    rng = rng_for("locust")
    seconds = 2.0
    t = clock(seconds)
    buzz = np.zeros(len(t))
    for _ in range(12):
        # Whole-number cycle counts over the loop, for the pitch and the flutter alike, so every voice joins up.
        f = round(rng.uniform(165.0, 270.0) * seconds) / seconds
        flutter_rate = round(rng.uniform(9.0, 23.0) * seconds) / seconds
        phase = TWO_PI * f * t + rng.uniform(0, 6)
        reedy = sum(np.sin(n * phase) / n ** 1.1 for n in range(1, 9))
        flutter = 0.55 + 0.45 * np.sin(TWO_PI * flutter_rate * t + rng.uniform(0, 6))
        buzz += reedy * flutter * rng.uniform(0.5, 1.0)
    buzz = band(buzz, 150.0, 3200.0) / 12.0
    rustle = circular_noise(len(t), rng, 1800.0, 6500.0) * 0.18
    left = buzz * 0.9 + rustle
    right = np.roll(buzz, len(t) // 5) * 0.9 + np.roll(rustle, len(t) // 3)
    return stereo(left, right)


@effect
def LightningOrb():
    """A ball of lightning hurled from the coils: a rising electric buzz that spits sparks as it goes."""
    rng = rng_for("orb")
    t = clock(0.95)
    buzz_freq = 90.0 + 70.0 * np.clip(t / 0.4, 0, 1)
    buzz = np.sign(sweep(buzz_freq)) * 0.4 + sweep(buzz_freq * 2.01) * 0.3
    zap = sweep(2600.0 * np.exp(-t / 0.08) + 300.0) * decay(t, 0.09) * 0.8
    sparks = crackle(len(t), rng, 0.004) * swell(t, 0.25)
    return wide(band(buzz, 80.0, 4000.0) * rise(t, 0.03) * decay(t, 0.38) + zap + sparks * 0.9, rng, 9.0)


@effect
def ShockZap():
    """A ship caught by a lightning ball: a hard zap and a stuttering buzz as the current holds it."""
    rng = rng_for("shockzap")
    t = clock(0.75)
    snap = high(white(len(t), rng), 2200.0) * decay(t, 0.02) * 2.2
    drop = sweep(1900.0 * np.exp(-t / 0.05) + 160.0) * decay(t, 0.12) * 0.9
    stutter = (0.5 + 0.5 * np.sign(np.sin(TWO_PI * 17.0 * t))) * np.sign(sweep(np.full(len(t), 62.0))) * decay(t, 0.3) * 0.45
    return wide(snap + drop + band(stutter, 60.0, 3500.0) + crackle(len(t), rng, 0.003) * decay(t, 0.35) * 0.8, rng, 6.0)


@effect
def PlasmaCharge():
    """The Plasma Lance gathering itself: a climbing whine and a swelling hum, a second long, cut off at the top."""
    rng = rng_for("plasmacharge")
    t = clock(1.0)
    climb = 160.0 + 1500.0 * (t / t[-1]) ** 1.7
    whine = sum(sweep(climb * d) * g for d, g in ((1.0, 0.45), (1.006, 0.35), (2.0, 0.18), (3.01, 0.08)))
    tremolo = 0.65 + 0.35 * np.sin(TWO_PI * np.cumsum(4.0 + 22.0 * t) / SR)
    hum = low(white(len(t), rng), 300.0) * 1.4
    return wide((whine * tremolo + hum) * (0.15 + 0.85 * (t / t[-1]) ** 1.3), rng, 10.0)


@effect
def PlasmaLance():
    """The lance firing: a deep blast, a searing tear of violet light, and a long roar falling away."""
    rng = rng_for("plasmalance")
    t = clock(1.5)
    tear = high(white(len(t), rng), 1500.0) * decay(t, 0.05) * 1.8
    roar = sum(sweep((900.0 * np.exp(-t / 0.35) + 110.0) * d) * g for d, g in ((1.0, 0.5), (1.012, 0.4), (0.5, 0.35)))
    body = low(white(len(t), rng), 500.0) * decay(t, 0.4) * 2.2
    return wide(tear + roar * rise(t, 0.01) * decay(t, 0.45) + body + boom(t, rng, 38.0, 0.45) * 1.4, rng, 12.0)


@effect
def StarlightBolt():
    """The Starlight Cruiser's pulse: a deep electric whump, a falling buzz of current, and a crackle as the ring of
    lightning flies off. Deep and heavy, not a laser chirp."""
    rng = rng_for("starlight")
    t = clock(0.6)
    thump = boom(t, rng, 52.0, 0.15) * 1.6
    fall = 540.0 * np.exp(-t / 0.07) + 82.0
    current = sweep(fall) * 0.6 + np.sign(sweep(fall * 1.004)) * 0.35 + sweep(fall * 0.5) * 0.4
    current = band(current, 50.0, 1800.0) * rise(t, 0.004) * decay(t, 0.17) * 1.15
    crack = band(white(len(t), rng), 1200.0, 4500.0) * decay(t, 0.01) * 0.7
    sparks = crackle(len(t), rng, 0.003, 900.0, 4000.0) * decay(t, 0.22, 0.03) * 0.3
    return wide(thump + current + crack + sparks, rng, 7.0)


@effect
def FireballLaunch():
    """A deck mortar lobbing a fireball: a deep thump and a roaring whoosh of flame."""
    rng = rng_for("fireballlaunch")
    t = clock(0.8)
    thump = boom(t, rng, 70.0, 0.16) * 1.4
    whoosh = low(white(len(t), rng), 1400.0) * swell(t, 0.12) * 1.5
    flame = crackle(len(t), rng, 0.003, 600.0, 4000.0) * swell(t, 0.2) * 0.8
    return wide(thump + whoosh + flame, rng, 8.0)


@effect
def FireballImpact():
    """A fireball bursting on a hull: a blast and a crackling tail of fire."""
    rng = rng_for("fireballimpact")
    t = clock(1.2)
    blast = low(white(len(t), rng), 900.0) * decay(t, 0.18) * 2.4
    fire = crackle(len(t), rng, 0.004, 500.0, 5000.0) * decay(t, 0.5, 0.05) * 1.1
    return wide(blast + fire + boom(t, rng, 52.0, 0.3) * 1.3, rng, 10.0)


@effect
def PlatingCrack():
    """A fireball wrenching a steel plate loose: a ringing clang with a tearing crack under it."""
    rng = rng_for("platingcrack")
    t = clock(0.6)
    clang = metal(t, (410.0, 1130.0, 1710.0, 2630.0), 0.22, 1.6)
    crack = band(white(len(t), rng), 900.0, 6000.0) * decay(t, 0.04) * 1.4
    return wide(clang + crack + boom(t, rng, 95.0, 0.08) * 0.7, rng, 6.0)


@effect
def PlatingShatter():
    """The last of a ship's steel plating giving way: metal ripping, plates ringing as they fly, and a heavy blast."""
    rng = rng_for("platingshatter")
    t = clock(2.0)
    out = low(white(len(t), rng), 700.0) * decay(t, 0.3) * 2.0 + boom(t, rng, 42.0, 0.5) * 1.5
    rip = band(white(len(t), rng), 600.0, 5000.0) * swell(t, 0.06) * decay(t, 0.25) * 1.6
    out += rip
    for k in range(9):
        start = 0.05 + k * 0.14 + rng.uniform(0, 0.08)
        tail = t[: len(t) - int(start * SR)]
        base = rng.uniform(350.0, 900.0)
        at(out, start, metal(tail, (base, base * 2.76, base * 4.1), 0.18, 1.1), 0.9 - 0.07 * k)
    return wide(out, rng, 14.0)


@effect
def TurretVolley():
    """One of Tartarus Aloft's turrets firing: a crisp, heavy report with the clunk of the turret ring."""
    rng = rng_for("turret")
    t = clock(0.65)
    report = band(white(len(t), rng), 250.0, 3200.0) * decay(t, 0.1) * 1.8
    clunk = metal(t, (240.0, 610.0), 0.06, 0.6) + band(white(len(t), rng), 100.0, 600.0) * decay(t, 0.03) * 0.8
    return wide(report + clunk + boom(t, rng, 78.0, 0.2) * 1.3, rng, 7.0)


@effect
def WaterCannon():
    """The Tidebreaker's water cannons: a strong wave blast. A deep surge thumps out, a wall of water roars up and
    crashes, and foaming white water hisses away after it."""
    rng = rng_for("watercannon")
    t = clock(1.5)
    surge = boom(t, rng, 46.0, 0.3) * 1.7
    mass = band(white(len(t), rng), 70.0, 420.0) * rise(t, 0.02) * decay(t, 0.45) * 2.6
    crash = band(white(len(t), rng), 260.0, 2600.0) * swell(t, 0.11) * 1.9
    foam = band(white(len(t), rng), 1800.0, 8000.0) * swell(t, 0.22) * 0.85
    # The wave's roar opens up as it breaks: a lowpass sweeping from dull to bright and back down.
    roar = white(len(t), rng)
    opening = low(roar, 500.0) * decay(t, 0.12) + low(roar, 1600.0) * swell(t, 0.16) * 0.9
    mono = surge + mass + crash + foam + opening * 1.2
    fade = np.clip((t[-1] - t) / 0.25, 0.0, 1.0)
    return wide(mono * fade, rng, 12.0)


@effect
def WaterSplash():
    """A water jet bursting against a hull: a slap of spray and droplets falling away."""
    rng = rng_for("watersplash")
    t = clock(0.8)
    slap = low(white(len(t), rng), 2600.0) * rise(t, 0.004) * decay(t, 0.08) * 2.0
    spray = band(white(len(t), rng), 2500.0, 8000.0) * decay(t, 0.25) * 0.7
    drops = np.zeros(len(t))
    for _ in range(10):
        start = rng.uniform(0.08, 0.6)
        tail = t[: len(t) - int(start * SR)]
        at(drops, start, sweep(np.full(len(tail), rng.uniform(1400.0, 3200.0)) * (1.0 + 0.6 * np.exp(-tail / 0.01))) * decay(tail, 0.018), 0.35)
    return wide(slap + spray + drops, rng, 8.0)


@effect
def FrostCast():
    """Shimmering high crystalline chime tones with a crisp icy crackle sweep."""
    rng = rng_for("frostcast")
    t = clock(0.65)
    chime = metal(t, (1568.0, 2093.0, 2637.0, 3520.0), 0.22, 0.9) * rise(t, 0.015)
    shimmer = np.zeros(len(t))
    for k, freq in enumerate((1760.0, 2349.0, 3136.0, 4186.0)):
        start = 0.04 + k * 0.055
        tail = t[: len(t) - int(start * SR)]
        at(shimmer, start, np.sin(TWO_PI * freq * tail) * rise(tail, 0.006) * decay(tail, 0.16), 0.32)
    crackle_air = band(white(len(t), rng), 2600.0, 9000.0) * swell(t, 0.14) * 0.85
    ice_snap = high(white(len(t), rng), 3800.0) * decay(t, 0.045, 0.02) * 0.55
    return wide(chime + shimmer + crackle_air + ice_snap, rng, 11.0)


@effect
def GravityImplode():
    """Reverse sub-bass pull-in sweep collapsing into a heavy low gravity thump."""
    rng = rng_for("gravityimplode")
    t = clock(0.85)
    pull_env = rise(t, 0.36) * np.where(t < 0.38, (t / 0.38) ** 2, np.exp(-(t - 0.38) / 0.05))
    pull_freq = 320.0 * np.exp(-t / 0.22) + 42.0
    pull = sweep(pull_freq) * pull_env * 1.4
    whoosh = band(white(len(t), rng), 180.0, 1600.0) * pull_env * 1.1
    hit_t = np.maximum(t - 0.38, 0.0)
    impact = (sweep(92.0 * np.exp(-hit_t / 0.045) + 34.0) * decay(hit_t, 0.28) * 1.9
              + low(white(len(t), rng), 520.0) * decay(t, 0.16, 0.38) * 1.5
              + metal(hit_t, (110.0, 165.0, 222.0), 0.18, 0.5) * (t >= 0.38))
    impact *= (t >= 0.38)
    return wide(pull + whoosh + impact, rng, 12.0)


@effect
def SoulDrain():
    """Eerie descending minor triad hum under a rising airy crimson-violet siphon tone."""
    rng = rng_for("souldrain")
    t = clock(0.8)
    env = swell(t, 0.24)
    hum = (np.sin(TWO_PI * (220.0 * (1.0 - 0.18 * t)) * t) * 0.5
           + np.sin(TWO_PI * (261.63 * (1.0 - 0.16 * t)) * t) * 0.4
           + np.sin(TWO_PI * (329.63 * (1.0 - 0.20 * t)) * t) * 0.35) * env
    siphon_freq = 280.0 + 620.0 * (t / t[-1]) ** 1.4 + 28.0 * np.sin(TWO_PI * 14.0 * t)
    siphon = sweep(siphon_freq) * swell(t, 0.52) * 0.65
    airy = band(white(len(t), rng), 900.0, 4600.0) * swell(t, 0.48) * 0.75
    return wide(hum + siphon + airy, rng, 13.0)


@effect
def PrismBeam():
    """Bright harmonic glass refraction chord bursting into a radiant solar beam rush."""
    rng = rng_for("prismbeam")
    t = clock(0.75)
    chord_freqs = (523.25, 659.25, 783.99, 1046.5, 1318.5, 1567.98)
    chord = np.zeros(len(t))
    for k, f in enumerate(chord_freqs):
        chord += np.sin(TWO_PI * f * t) * rise(t, 0.015 + k * 0.008) * decay(t, 0.34 - k * 0.02) * 0.28
    sparkle = metal(t, (2093.0, 2637.0, 3136.0, 4186.0), 0.18, 0.55) * rise(t, 0.01)
    rush = band(white(len(t), rng), 1100.0, 7200.0) * swell(t, 0.12) * 1.1
    body = sweep(440.0 * np.exp(-t / 0.18) + 220.0) * decay(t, 0.22) * 0.45
    return wide(chord + sparkle + rush + body, rng, 10.0)


@effect
def AcidSizzle():
    """Wet splash transient followed by bubbling filtered noise and high corrosive hiss."""
    rng = rng_for("acidsizzle")
    t = clock(0.75)
    splash = low(white(len(t), rng), 2100.0) * rise(t, 0.006) * decay(t, 0.11) * 1.6
    hiss = band(white(len(t), rng), 3200.0, 9500.0) * rise(t, 0.02) * decay(t, 0.34) * 1.1
    bubbles = np.zeros(len(t))
    for _ in range(18):
        start = rng.uniform(0.03, 0.62)
        tail = t[: len(t) - int(start * SR)]
        f0 = rng.uniform(420.0, 1450.0)
        at(bubbles, start, sweep(f0 * (1.0 + 1.15 * (1.0 - np.exp(-tail / 0.02)))) * decay(tail, 0.028), rng.uniform(0.2, 0.42))
    return wide(splash + hiss + bubbles, rng, 9.0)


@effect
def LanceDrill():
    """Rapid corkscrew air-whir with pitch-modulated noise and a sharp metallic pierce."""
    rng = rng_for("lancedrill")
    t = clock(0.65)
    spin_rate = 18.0 + 26.0 * (t / t[-1])
    whir_mod = 0.5 + 0.5 * np.sin(TWO_PI * np.cumsum(spin_rate) / SR)
    whir = band(white(len(t), rng), 450.0, 3800.0) * (0.45 + 0.75 * whir_mod) * swell(t, 0.22) * 1.4
    drill_tone = sweep(360.0 + 520.0 * (t / t[-1]) + 140.0 * np.sin(TWO_PI * 28.0 * t)) * swell(t, 0.25) * 0.45
    pierce = (metal(t, (980.0, 1920.0, 3140.0), 0.14, 0.85) * rise(t, 0.005)
              + high(white(len(t), rng), 2600.0) * decay(t, 0.055) * 0.9)
    return wide(whir + drill_tone + pierce, rng, 7.0)


@effect
def RicochetPing():
    """Crisp metallic twang and fast downward/upward pitch-bent ricochet whistle."""
    rng = rng_for("ricochetping")
    t = clock(0.4)
    ping = metal(t, (1480.0, 2960.0, 4120.0), 0.09, 0.9) * rise(t, 0.002)
    whistle_freq = 2850.0 * np.exp(-t / 0.09) + 640.0 + 980.0 * np.exp(-((t - 0.12) / 0.055) ** 2)
    whistle = sweep(whistle_freq) * rise(t, 0.003) * decay(t, 0.11) * 0.85
    zip_air = band(white(len(t), rng), 1800.0, 6800.0) * decay(t, 0.06) * 0.65
    return wide(ping + whistle + zip_air, rng, 6.0)


@effect
def PurifyChime():
    """Warm ascending harp/bell cleansing arpeggio with gentle airy shimmer."""
    rng = rng_for("purifychime")
    t = clock(0.85)
    notes = (523.25, 659.25, 783.99, 1046.5, 1318.5)
    arp = np.zeros(len(t))
    for k, f in enumerate(notes):
        start = k * 0.075
        tail = t[: len(t) - int(start * SR)]
        tone = (np.sin(TWO_PI * f * tail) * 0.65
                + np.sin(TWO_PI * f * 2.0 * tail) * 0.25 * decay(tail, 0.16)
                + np.sin(TWO_PI * f * 3.0 * tail) * 0.12 * decay(tail, 0.09))
        at(arp, start, tone * rise(tail, 0.008) * decay(tail, 0.34), 0.52)
    shimmer = band(white(len(t), rng), 3400.0, 9600.0) * swell(t, 0.34) * 0.42
    return wide(arp + shimmer, rng, 12.0)


def raft_note(name, freq, seconds, held):
    """One note of Mistral's tune on Lyra's lyre, then the rafts passing it back: horns answering, farther and farther away."""
    rng = rng_for(name)
    t = clock(seconds)
    pluck = sum(np.sin(TWO_PI * freq * n * (1.0 + 0.0004 * n * n) * t) / n ** 1.1 * decay(t, 0.75 / n ** 0.7) for n in range(1, 9))
    pick = band(white(len(t), rng), 1200.0, 6000.0) * decay(t, 0.012) * 0.5
    signal = (pluck * rise(t, 0.003) + pick) * 0.6
    for k in range(3):
        start = 0.28 + k * 0.34
        tail = clock(seconds - start)
        breath = rise(tail, 0.05) * decay(tail, held)
        phase = np.cumsum(freq * 0.5 * (1.0 + 0.004 * np.sin(TWO_PI * 5.0 * tail + k))) / SR
        horn = sum(np.sin(TWO_PI * n * phase) / n ** 0.9 for n in range(1, 9))
        at(signal, start, low(horn, 1500.0 - 380.0 * k) * breath, 0.3 * 0.62 ** k)
    fade = np.clip((t[-1] - t) / 0.35, 0.0, 1.0)
    return wide(signal * fade, rng, 14.0)


@effect
def TuneLow():
    """The low note that steers the rafts, "hold steady": D, held long."""
    return raft_note("tunelow", 293.66, 2.2, 0.55)


@effect
def TuneHigh():
    """The high note that steers the rafts, "come round": the B above it, cut short."""
    return raft_note("tunehigh", 493.88, 1.7, 0.2)


@effect
def HornNote():
    """One G on Mistral's storm-horn. The game plays it at other pitches for the rest of her tune."""
    rng = rng_for("hornnote")
    t = clock(1.5)
    freq = 392.0 * (1.0 - 0.05 * np.exp(-t / 0.03)) * (1.0 + 0.006 * np.sin(TWO_PI * 5.2 * t) * rise(t, 0.4))
    phase = np.cumsum(freq) / SR
    brass = sum(np.sin(TWO_PI * n * phase) / n ** 0.75 for n in range(1, 14))
    under = sum(np.sin(TWO_PI * n * phase * 0.5) / n for n in range(1, 8))
    body = low(brass, 3400.0) + 0.55 * low(under, 1400.0)
    air = band(white(len(t), rng), 700.0, 3200.0) * 0.12
    shape = rise(t, 0.025) * (0.35 + 0.65 * decay(t, 0.45)) * np.clip((t[-1] - t) / 0.45, 0.0, 1.0)
    return wide(np.tanh((body + air) * 0.55) * shape, rng, 12.0)


@effect
def SungNote():
    """One G sung badly down a broken horn. The game plays it at other pitches for the rest of her tune."""
    rng = rng_for("sungnote")
    t = clock(1.4)
    # She slides up to the note and wavers once she's there.
    freq = 392.0 * (1.0 - 0.09 * np.exp(-t / 0.07)) * (1.0 + 0.016 * np.sin(TWO_PI * 5.8 * t + 0.6) * rise(t, 0.25))
    phase = np.cumsum(freq) / SR
    voice = sum(np.sin(TWO_PI * n * phase) / n ** 0.9 for n in range(1, 20))
    ah = 1.0 * band(voice, 620.0, 1000.0) + 0.75 * band(voice, 1050.0, 1450.0) + 0.3 * band(voice, 2500.0, 3100.0) + 0.45 * low(voice, 480.0)
    breath = band(white(len(t), rng), 900.0, 4200.0) * 0.16
    shape = rise(t, 0.06) * (0.5 + 0.5 * decay(t, 0.6)) * np.clip((t[-1] - t) / 0.4, 0.0, 1.0)
    return wide((ah + breath) * shape, rng, 10.0)


@effect
def HornCrack():
    """The storm-horn splits in the middle of a note, and what's left of the air hisses out."""
    rng = rng_for("horncrack")
    t = clock(1.6)
    crack = white(len(t), rng) * decay(t, 0.02) + band(white(len(t), rng), 300.0, 1800.0) * decay(t, 0.09) * 0.9
    freq = 330.0 * np.exp(-t / 0.55) + 70.0
    phase = np.cumsum(freq) / SR
    groan = low(sum(np.sin(TWO_PI * n * phase) / n ** 0.6 for n in range(1, 10)), 1800.0) * decay(t, 0.22) * 0.5
    ring = sum(np.sin(TWO_PI * f * t) * decay(t, 0.3) for f in (1130.0, 1790.0, 2610.0)) * 0.12
    hiss = band(white(len(t), rng), 1500.0, 6000.0) * decay(t, 0.45) * 0.16
    fade = np.clip((t[-1] - t) / 0.3, 0.0, 1.0)
    return wide((crack + groan + ring + hiss) * fade, rng, 14.0)


@looping
def WreckHornLoop():
    """Mission 7: cyclone wind blowing through the Weather Eye's broken brass storm-horn, stuck on D (the first note of Mistral's tune)."""
    rng = rng_for("wreckhornloop")
    seconds = 3.0
    t = clock(seconds)
    n = len(t)
    # Exact integer cycles per 3.0 s loop so both tone and vibrato join seamlessly with zero click.
    f4 = round(293.66 * seconds) / seconds  # D4 (~293.67 Hz)
    f3 = f4 * 0.5                          # D3 (~146.83 Hz)
    # Round f3's cycles separately so f3 is also exact integer cycles over 3.0 s.
    f3 = round(f3 * seconds) / seconds
    wf = round(0.67 * seconds) / seconds
    phase4 = TWO_PI * f4 * t + (f4 * 0.004 / wf) * np.sin(TWO_PI * wf * t + 0.4)
    phase3 = TWO_PI * f3 * t + (f3 * 0.004 / wf) * np.sin(TWO_PI * wf * t + 0.4)
    # Hollow broken brass horn with natural high-harmonic rolloff (no non-circular filter transient at seam).
    horn_hi = sum(np.sin(k * phase4) / (k ** 1.45) for k in range(1, 7))
    horn_lo = sum(np.sin(k * phase3) / (k ** 1.35) for k in range(1, 7))
    horn_body = horn_hi * 0.65 + horn_lo * 0.72
    # Gentle cyclone gust swelling the horn across the loop.
    swell = 0.72 + 0.28 * np.sin(TWO_PI * (1.0 / seconds) * t - 0.8)
    # Use circular_noise directly (filtering non-circularly breaks loop seams).
    shimmer = circular_noise(n, rng, 260.0, 1200.0) * 0.14 * swell
    wind = circular_noise(n, rng, 140.0, 2200.0) * (0.28 + 0.12 * swell)
    hiss = circular_noise(n, rng, 2200.0, 5200.0) * 0.06
    core = np.tanh((horn_body * swell + shimmer + wind + hiss) * 0.58)
    right_core = np.tanh((np.roll(horn_body, n // 40) * swell + np.roll(shimmer, n // 3) + np.roll(wind, n // 3) + np.roll(hiss, n // 5)) * 0.58)
    return stereo(core, right_core)


@effect
def TownBell():
    """One stroke of a small town's church bell, heard across open sky."""
    rng = rng_for("townbell")
    t = clock(4.2)
    partials = ((0.5, 0.45, 1.9), (1.0, 0.8, 1.3), (1.19, 0.6, 1.0), (1.5, 0.35, 0.8), (2.0, 0.7, 0.7), (2.74, 0.3, 0.4), (4.1, 0.16, 0.2))
    ring = sum(g * np.sin(TWO_PI * 311.13 * f * t + 0.6 * np.sin(TWO_PI * 0.9 * t + f)) * decay(t, tau) for f, g, tau in partials)
    strike = band(white(len(t), rng), 900.0, 3200.0) * decay(t, 0.015) * 0.35
    fade = np.clip((t[-1] - t) / 0.6, 0.0, 1.0)
    return wide(low(ring * rise(t, 0.004) + strike, 2600.0) * fade, rng, 16.0)

@effect
def CrewCheer():
    """A gun crew cheering all at once: a couple of dozen voices sliding up to a shout and falling away."""
    rng = rng_for("crewcheer")
    seconds = 2.6
    t = clock(seconds)
    out = np.zeros(len(t))
    for k in range(26):
        start = rng.uniform(0.0, 0.35) + (0.9 if k % 3 == 0 else 0.0)
        tail = clock(seconds - start)
        pitch = rng.uniform(125.0, 290.0)
        freq = pitch * (0.8 + 0.45 * np.exp(-((tail - 0.35) / 0.4) ** 2)) * (1.0 + 0.02 * np.sin(TWO_PI * rng.uniform(4.0, 7.0) * tail + k))
        phase = np.cumsum(freq) / SR
        voice = sum(np.sin(TWO_PI * n * phase) / n ** 0.8 for n in range(1, 16))
        shift = rng.uniform(0.9, 1.15)
        mouth = band(voice, 560.0 * shift, 950.0 * shift) + 0.7 * band(voice, 1050.0 * shift, 1600.0 * shift) + 0.25 * band(voice, 2400.0, 3200.0)
        at(out, start, mouth * rise(tail, 0.07) * decay(tail, rng.uniform(0.5, 0.9)), 0.09)
    air = band(white(len(t), rng), 700.0, 3600.0) * rise(t, 0.12) * decay(t, 0.8) * 0.12
    fade = np.clip((t[-1] - t) / 0.5, 0.0, 1.0)
    return wide((out + air) * fade, rng, 18.0)

@effect
def DogWhistle():
    """One short note on a trainer's brass whistle: a pea rattling in a hard, high tone."""
    rng = rng_for("dogwhistle")
    seconds = 0.34
    t = clock(seconds)
    freq = 2350.0 * (1.0 + 0.035 * np.sin(TWO_PI * 38.0 * t)) * (0.94 + 0.06 * rise(t, 0.03))
    phase = np.cumsum(freq) / SR
    tone = np.sin(TWO_PI * phase) + 0.22 * np.sin(TWO_PI * 2.0 * phase) + 0.08 * np.sin(TWO_PI * 3.0 * phase)
    breath = band(white(len(t), rng), 1800.0, 5200.0) * 0.35
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide((tone * (0.8 + 0.2 * np.sin(TWO_PI * 38.0 * t)) + breath) * rise(t, 0.012) * fade, rng, 6.0)

@effect
def BrassBark():
    """Cinder's bark: a big dog's, out of a brass chest with a furnace in it."""
    rng = rng_for("brassbark")
    seconds = 0.62
    t = clock(seconds)
    out = np.zeros(len(t))
    for start, size, pitch in ((0.0, 1.0, 215.0), (0.24, 0.75, 190.0)):
        tail = clock(seconds - start)
        freq = pitch * (0.7 + 0.75 * np.exp(-((tail - 0.035) / 0.045) ** 2))
        phase = np.cumsum(freq) / SR
        voice = sum(np.sin(TWO_PI * n * phase) / n ** 0.7 for n in range(1, 18))
        mouth = band(voice, 420.0, 900.0) + 0.7 * band(voice, 1000.0, 1900.0) + band(white(len(tail), rng), 500.0, 2600.0) * 0.5
        clang = sum(np.sin(TWO_PI * f * tail) * g for f, g in ((523.0, 0.25), (871.0, 0.16), (1340.0, 0.1))) * decay(tail, 0.11)
        at(out, start, (mouth * rise(tail, 0.008) * decay(tail, 0.075) + clang * rise(tail, 0.004)) * size, 0.8)
    fade = np.clip((t[-1] - t) / 0.08, 0.0, 1.0)
    return wide(out * fade, rng, 10.0)


@effect
def SilkTear():
    """Taut black silk ripping cleanly across the seam when Sable folds a contract."""
    rng = rng_for("silktear")
    seconds = 0.36
    t = clock(seconds)
    snag = band(white(len(t), rng), 2200.0, 6800.0) * rise(t, 0.003) * decay(t, 0.025) * 1.15
    flutter = 0.65 + 0.35 * np.sin(TWO_PI * (42.0 + 23.0 * np.clip(t / 0.28, 0.0, 1.0)) * t + 0.4 * np.sin(TWO_PI * 11.0 * t))
    gate = np.where(t < 0.28, rise(t, 0.008), decay(t, 0.018, 0.28))
    body = band(white(len(t), rng), 1400.0, 5600.0) * flutter * gate * 0.9
    sheen = band(white(len(t), rng), 5000.0, 9500.0) * flutter * gate * 0.55
    friction = np.sin(TWO_PI * np.cumsum(1650.0 + 1350.0 * np.clip(t / 0.28, 0.0, 1.0)) / SR) * gate * flutter * 0.09
    fade = np.clip((t[-1] - t) / 0.045, 0.0, 1.0)
    return wide((snag + body + sheen + friction) * fade, rng, 7.0)


@effect
def SilkBurnHiss():
    """A wax-sealed silk contract catching on hot brazier coals with crackles and ember whoosh."""
    rng = rng_for("silkburnhiss")
    seconds = 1.15
    t = clock(seconds)
    sizzle = band(white(len(t), rng), 3200.0, 9200.0) * rise(t, 0.015) * decay(t, 0.34) * 0.78
    whoosh = band(white(len(t), rng), 180.0, 750.0) * rise(t, 0.06) * decay(t, 0.45) * 0.68
    out = sizzle + whoosh
    for k in range(14):
        start = 0.05 + k * 0.068 + float(rng.uniform(-0.02, 0.02))
        start = max(0.01, min(start, seconds - 0.08))
        tail = clock(seconds - start)
        pop = band(white(len(tail), rng), 2800.0, 8200.0) * rise(tail, 0.001) * decay(tail, 0.008)
        gain = float(rng.uniform(0.35, 0.95)) * (1.0 - 0.55 * (start / seconds))
        at(out, start, pop, gain)
    fade = np.clip((t[-1] - t) / 0.14, 0.0, 1.0)
    return wide(out * fade, rng, 11.0)


@effect
def CoinClink():
    """A tarnished silver coin dropped onto wood and slate with two crisp settle bounces."""
    rng = rng_for("coinclink")
    seconds = 0.52
    t = clock(seconds)
    out = np.zeros(len(t))
    partials = ((2860.0, 0.42, 0.14), (4130.0, 0.32, 0.11), (5890.0, 0.24, 0.085), (7420.0, 0.16, 0.07), (9180.0, 0.1, 0.055))
    for start, gain, ring_scale in ((0.0, 1.0, 1.0), (0.115, 0.48, 0.72), (0.19, 0.22, 0.48)):
        tail = clock(seconds - start)
        ring = sum(np.sin(TWO_PI * f * tail) * g * decay(tail, tau * ring_scale) for f, g, tau in partials)
        click = band(white(len(tail), rng), 3500.0, 9000.0) * rise(tail, 0.001) * decay(tail, 0.004) * 0.55
        at(out, start, (ring + click) * rise(tail, 0.001), gain)
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide(out * fade, rng, 6.0)


@effect
def SearchlightPing():
    """Mechanical iron shutter snap followed by a tense sweeping brass-and-glass alert ping."""
    rng = rng_for("searchlightping")
    seconds = 0.58
    t = clock(seconds)
    shutter = band(white(len(t), rng), 900.0, 3200.0) * rise(t, 0.002) * decay(t, 0.018) * 0.85
    thump = sweep(180.0 - 85.0 * np.clip(t / 0.06, 0.0, 1.0)) * rise(t, 0.002) * decay(t, 0.04) * 0.55
    ping_env = rise(t, 0.012) * decay(t, 0.22, 0.01)
    ping_freq = 740.0 + 44.0 * np.clip(t / 0.18, 0.0, 1.0)
    ping = (
        np.sin(TWO_PI * np.cumsum(ping_freq) / SR) * 0.65
        + np.sin(TWO_PI * 1046.5 * t) * 0.28 * decay(t, 0.18, 0.01)
        + np.sin(TWO_PI * 1568.0 * t) * 0.22 * decay(t, 0.12, 0.01)
    ) * ping_env
    fade = np.clip((t[-1] - t) / 0.08, 0.0, 1.0)
    return wide((shutter + thump + ping) * fade, rng, 9.0)


@effect
def DoorKnock():
    """Three measured wooden knuckle knocks on Nora's painted Free Haven door."""
    rng = rng_for("doorknock")
    seconds = 0.84
    t = clock(seconds)
    out = np.zeros(len(t))
    for start, pitch_shift, gain in ((0.02, 1.0, 1.0), (0.26, 0.96, 0.86), (0.50, 1.03, 0.94)):
        tail = clock(seconds - start)
        f1 = (185.0 - 55.0 * np.clip(tail / 0.045, 0.0, 1.0)) * pitch_shift
        f2 = (365.0 - 85.0 * np.clip(tail / 0.035, 0.0, 1.0)) * pitch_shift
        body = (sweep(f1) * 0.75 + sweep(f2) * 0.38) * rise(tail, 0.002) * decay(tail, 0.032)
        knuckle = band(white(len(tail), rng), 800.0, 2600.0) * rise(tail, 0.001) * decay(tail, 0.009) * 0.55
        at(out, start, body + knuckle, gain)
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide(out * fade, rng, 8.0)


@effect
def IronGrateDrop():
    """Metallic unlatch clank, heavy iron grate swinging down, and Undertow wind whoosh."""
    rng = rng_for("irongratedrop")
    seconds = 1.45
    t = clock(seconds)
    latch = band(white(len(t), rng), 1100.0, 3400.0) * rise(t, 0.002) * decay(t, 0.028) * 0.9
    swing_t = np.clip(t - 0.14, 0.0, None)
    swing_gate = np.where(t >= 0.14, 1.0, 0.0)
    groan = sweep(120.0 - 52.0 * np.clip(swing_t / 0.55, 0.0, 1.0)) * rise(swing_t, 0.01) * decay(swing_t, 0.22) * swing_gate * 0.8
    wind = band(white(len(t), rng), 180.0, 620.0) * np.clip((t - 0.18) / 0.2, 0.0, 1.0) * decay(np.clip(t - 0.3, 0.0, None), 0.45) * 0.72
    slam = np.zeros(len(t))
    tail = clock(seconds - 0.48)
    hit = sweep(95.0 - 48.0 * np.clip(tail / 0.12, 0.0, 1.0)) * rise(tail, 0.002) * decay(tail, 0.12) * 1.15
    ring = band(white(len(tail), rng), 600.0, 2200.0) * rise(tail, 0.002) * decay(tail, 0.09) * 0.65
    at(slam, 0.48, hit + ring, 1.0)
    fade = np.clip((t[-1] - t) / 0.12, 0.0, 1.0)
    return wide((latch + groan + wind + slam) * fade, rng, 10.0)


@effect
def ChainRattle():
    """Bright metallic clinking cluster of heavy keyring and anchor-chain links."""
    rng = rng_for("chainrattle")
    seconds = 0.78
    t = clock(seconds)
    out = np.zeros(len(t))
    for start, lo, hi, gain in (
        (0.02, 2200.0, 5200.0, 0.85),
        (0.11, 1800.0, 4400.0, 0.70),
        (0.22, 2600.0, 6000.0, 0.92),
        (0.36, 1900.0, 4700.0, 0.62),
        (0.49, 2400.0, 5600.0, 0.78),
    ):
        tail = clock(seconds - start)
        clink = band(white(len(tail), rng), lo, hi) * rise(tail, 0.001) * decay(tail, 0.024)
        ping = sweep(lo * 0.6 + np.zeros_like(tail)) * rise(tail, 0.001) * decay(tail, 0.036) * 0.35
        at(out, start, clink + ping, gain)
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide(out * fade, rng, 9.0)


@effect
def FurnaceSizzle():
    """Hot iron impact followed by high-band steam/sizzle hiss and ember crackle."""
    rng = rng_for("furnacesizzle")
    seconds = 1.05
    t = clock(seconds)
    impact = sweep(140.0 - 65.0 * np.clip(t / 0.06, 0.0, 1.0)) * rise(t, 0.002) * decay(t, 0.055) * 0.85
    hiss = band(white(len(t), rng), 2600.0, 7400.0) * rise(t, 0.015) * decay(t, 0.36) * 0.72
    crackle = band(white(len(t), rng), 1400.0, 4200.0) * (np.sin(2 * np.pi * 23.0 * t) > 0.6).astype(float) * decay(t, 0.32) * 0.38
    fade = np.clip((t[-1] - t) / 0.1, 0.0, 1.0)
    return wide((impact + hiss + crackle) * fade, rng, 9.5)


@effect
def FlailImpactHeavy():
    """Deep sub-thud, crunchy mid-metal clatter, and dark iron ring decay."""
    rng = rng_for("flailimpactheavy")
    seconds = 0.68
    t = clock(seconds)
    thud = sweep(130.0 - 82.0 * np.clip(t / 0.09, 0.0, 1.0)) * rise(t, 0.001) * decay(t, 0.11) * 1.25
    crunch = band(white(len(t), rng), 450.0, 2200.0) * rise(t, 0.002) * decay(t, 0.05) * 0.95
    ring = (sweep(310.0 + np.zeros_like(t)) * 0.35 + sweep(462.0 + np.zeros_like(t)) * 0.22) * rise(t, 0.002) * decay(t, 0.18)
    fade = np.clip((t[-1] - t) / 0.08, 0.0, 1.0)
    return wide((thud + crunch + ring) * fade, rng, 8.5)


@effect
def LeverClunk():
    """Ratcheting steel lever pull ending in a heavy low mechanical lock clunk."""
    rng = rng_for("leverclunk")
    seconds = 0.56
    t = clock(seconds)
    out = np.zeros(len(t))
    for start, freq, gain in ((0.02, 420.0, 0.55), (0.14, 380.0, 0.62)):
        tail = clock(seconds - start)
        tick = band(white(len(tail), rng), 1100.0, 3200.0) * rise(tail, 0.001) * decay(tail, 0.015) * 0.7
        body = sweep(freq + np.zeros_like(tail)) * rise(tail, 0.001) * decay(tail, 0.02) * 0.4
        at(out, start, tick + body, gain)
    tail = clock(seconds - 0.26)
    clunk = sweep(165.0 - 95.0 * np.clip(tail / 0.06, 0.0, 1.0)) * rise(tail, 0.002) * decay(tail, 0.065) * 1.2
    lock = band(white(len(tail), rng), 500.0, 1900.0) * rise(tail, 0.002) * decay(tail, 0.04) * 0.75
    at(out, 0.26, clunk + lock, 1.0)
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide(out * fade, rng, 8.0)


@effect
def WaxSealBreak():
    """Brittle crimson wax snapping cleanly, followed by stiff parchment unfolding."""
    rng = rng_for("waxsealbreak")
    seconds = 0.54
    t = clock(seconds)
    out = np.zeros(len(t))
    # Initial brittle wax crack
    crack = band(white(len(t), rng), 1600.0, 6200.0) * rise(t, 0.001) * decay(t, 0.014) * 1.15
    snap_body = sweep(290.0 - 165.0 * np.clip(t / 0.035, 0.0, 1.0)) * rise(t, 0.001) * decay(t, 0.022) * 0.65
    out += crack + snap_body
    # Secondary tiny wax chip
    t2 = clock(seconds - 0.045)
    chip = band(white(len(t2), rng), 2400.0, 7400.0) * rise(t2, 0.001) * decay(t2, 0.009) * 0.62
    at(out, 0.045, chip, 1.0)
    # Stiff parchment rustle/unfold
    t3 = clock(seconds - 0.11)
    flutter = 0.65 + 0.35 * np.sin(TWO_PI * 24.0 * t3 + 0.3 * np.sin(TWO_PI * 7.0 * t3))
    rustle = band(white(len(t3), rng), 1800.0, 7200.0) * flutter * rise(t3, 0.035) * decay(t3, 0.14) * 0.48
    at(out, 0.11, rustle, 1.0)
    fade = np.clip((t[-1] - t) / 0.07, 0.0, 1.0)
    return wide(out * fade, rng, 7.5)


@effect
def QuillScratch():
    """Two deliberate dry nib-on-parchment strokes across Cassian's ledger."""
    rng = rng_for("quillscratch")
    seconds = 0.64
    t = clock(seconds)
    out = np.zeros(len(t))
    for start, dur, lo, hi, gain in (
        (0.03, 0.21, 2200.0, 6800.0, 0.92),
        (0.32, 0.24, 1900.0, 6400.0, 1.0),
    ):
        tail = clock(seconds - start)
        win = np.where(tail <= dur, np.sin(np.pi * np.clip(tail / dur, 0.0, 1.0)) ** 0.7, 0.0)
        grain = 0.65 + 0.35 * np.sin(TWO_PI * 52.0 * tail + 0.5 * np.sin(TWO_PI * 13.0 * tail))
        nib = band(white(len(tail), rng), lo, hi) * grain * win
        paper = band(white(len(tail), rng), 900.0, 2100.0) * win * 0.28
        click = band(white(len(tail), rng), 3200.0, 7800.0) * rise(tail, 0.001) * decay(tail, 0.007) * 0.35
        at(out, start, nib + paper + click, gain)
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide(out * fade, rng, 6.5)


@effect
def ParleyChime():
    """Low resonant brass pocket-watch and ship-bell chime marking a standoff beat."""
    rng = rng_for("parleychime")
    seconds = 0.98
    t = clock(seconds)
    base = 329.63  # E4, matching Cassian's E minor key
    partials = ((1.0, 0.82, 0.42), (1.50, 0.40, 0.32), (2.01, 0.48, 0.26), (2.76, 0.22, 0.18), (4.07, 0.14, 0.11))
    bell = sum(g * np.sin(TWO_PI * base * f * t) * decay(t, tau) for f, g, tau in partials)
    hammer = band(white(len(t), rng), 1800.0, 5600.0) * rise(t, 0.001) * decay(t, 0.008) * 0.42
    fade = np.clip((t[-1] - t) / 0.18, 0.0, 1.0)
    return wide((low(bell, 3600.0) * rise(t, 0.002) + hammer) * fade, rng, 11.0)


@effect
def HarnessCrackle():
    """High-voltage Prime Core lightning arc snap, sizzling hum, and rib-jolt thump."""
    rng = rng_for("harnesscrackle")
    seconds = 0.76
    t = clock(seconds)
    out = np.zeros(len(t))
    # Rib-jolt low thump
    thump = sweep(155.0 - 95.0 * np.clip(t / 0.08, 0.0, 1.0)) * rise(t, 0.001) * decay(t, 0.09) * 0.82
    # Continuous electrical buzz hum
    buzz = (np.sin(TWO_PI * 120.0 * t) * 0.45 + np.sin(TWO_PI * 240.0 * t) * 0.25 + np.sin(TWO_PI * 360.0 * t) * 0.18)
    sizzle = band(white(len(t), rng), 2600.0, 9200.0) * rise(t, 0.004) * decay(t, 0.28) * 0.72
    out += thump + buzz * rise(t, 0.004) * decay(t, 0.22) * 0.42 + sizzle
    # Crackling arc bursts
    for start, gain in ((0.0, 1.05), (0.06, 0.78), (0.14, 0.92), (0.23, 0.65), (0.34, 0.58), (0.48, 0.40)):
        tail = clock(seconds - start)
        arc = band(white(len(tail), rng), 3200.0, 10500.0) * rise(tail, 0.001) * decay(tail, 0.011)
        zap = sweep(1900.0 - 1150.0 * np.clip(tail / 0.025, 0.0, 1.0)) * rise(tail, 0.001) * decay(tail, 0.018) * 0.35
        at(out, start, arc + zap, gain)
    fade = np.clip((t[-1] - t) / 0.10, 0.0, 1.0)
    return wide(out * fade, rng, 10.5)


@effect
def ChainLockShut():
    """Heavy iron chain link clink followed by a cold steel padlock bolt slamming shut."""
    rng = rng_for("chainlockshut")
    seconds = 0.68
    t = clock(seconds)
    out = np.zeros(len(t))
    # Two chain clinks
    for start, lo, hi, gain in ((0.02, 2200.0, 5600.0, 0.76), (0.13, 1900.0, 4900.0, 0.68)):
        tail = clock(seconds - start)
        clink = band(white(len(tail), rng), lo, hi) * rise(tail, 0.001) * decay(tail, 0.02)
        ping = sweep(lo * 0.58 + np.zeros_like(tail)) * rise(tail, 0.001) * decay(tail, 0.032) * 0.32
        at(out, start, clink + ping, gain)
    # Cold steel bolt slamming shut
    tail = clock(seconds - 0.27)
    bolt = sweep(220.0 - 125.0 * np.clip(tail / 0.055, 0.0, 1.0)) * rise(tail, 0.001) * decay(tail, 0.068) * 1.25
    clack = band(white(len(tail), rng), 750.0, 3100.0) * rise(tail, 0.001) * decay(tail, 0.028) * 0.95
    ring = (
        np.sin(TWO_PI * 645.0 * tail) * 0.28 * decay(tail, 0.14)
        + np.sin(TWO_PI * 1090.0 * tail) * 0.20 * decay(tail, 0.10)
        + np.sin(TWO_PI * 1720.0 * tail) * 0.12 * decay(tail, 0.07)
    )
    at(out, 0.27, bolt + clack + ring, 1.0)
    fade = np.clip((t[-1] - t) / 0.08, 0.0, 1.0)
    return wide(out * fade, rng, 8.5)


@effect
def RaceCountdownPip():
    """Crisp brass airship-race countdown pip before the starting horn."""
    rng = rng_for("racecountdownpip")
    seconds = 0.24
    t = clock(seconds)
    tone = (
        np.sin(TWO_PI * 880.0 * t) * 0.65
        + np.sin(TWO_PI * 1760.0 * t) * 0.25
    ) * rise(t, 0.004) * decay(t, 0.09)
    click = band(white(len(t), rng), 2000.0, 5200.0) * decay(t, 0.014) * 0.25
    return wide(tone + click, rng, 5.0)


@effect
def RaceStartHorn():
    """Bright twin-tone brass Cloud-Ring starting horn with turbine roar."""
    rng = rng_for("racestarthorn")
    seconds = 0.85
    t = clock(seconds)
    horn = (
        np.sin(TWO_PI * 440.0 * t) * 0.50
        + np.sin(TWO_PI * 659.25 * t) * 0.42
        + np.sin(TWO_PI * 880.0 * t) * 0.24
        + np.sin(TWO_PI * 1318.5 * t) * 0.12
    ) * rise(t, 0.015) * decay(t, 0.42)
    steam = band(white(len(t), rng), 600.0, 2800.0) * rise(t, 0.02) * decay(t, 0.35) * 0.30
    fade = np.clip((t[-1] - t) / 0.08, 0.0, 1.0)
    return wide((horn + steam) * fade, rng, 10.0)


@effect
def GateRingChime():
    """Sparkling ascending brass-bell chime when threading a Cloud-Ring gate."""
    rng = rng_for("gateringchime")
    seconds = 0.48
    t = clock(seconds)
    out = np.zeros(len(t))
    n1 = clock(0.28)
    at(out, 0.0, (np.sin(TWO_PI * 987.77 * n1) * 0.55 + np.sin(TWO_PI * 1975.5 * n1) * 0.22) * rise(n1, 0.003) * decay(n1, 0.14), 1.0)
    n2 = clock(0.34)
    at(out, 0.09, (np.sin(TWO_PI * 1318.5 * n2) * 0.62 + np.sin(TWO_PI * 2637.0 * n2) * 0.25) * rise(n2, 0.003) * decay(n2, 0.18), 1.0)
    air = band(white(len(t), rng), 1800.0, 6200.0) * rise(t, 0.01) * decay(t, 0.14) * 0.22
    fade = np.clip((t[-1] - t) / 0.06, 0.0, 1.0)
    return wide((out + air) * fade, rng, 8.0)


@effect
def SlipstreamWhoosh():
    """Pressurized wind-tunnel slingshot whoosh when breaking out of a rival's wake."""
    rng = rng_for("slipstreamwhoosh")
    seconds = 0.68
    t = clock(seconds)
    whoosh = band(white(len(t), rng), 320.0, 3400.0) * rise(t, 0.06) * decay(t, 0.28) * 0.95
    whine = sweep(340.0 + 580.0 * np.clip(t / 0.32, 0.0, 1.0)) * rise(t, 0.03) * decay(t, 0.26) * 0.42
    fade = np.clip((t[-1] - t) / 0.08, 0.0, 1.0)
    return wide((whoosh + whine) * fade, rng, 11.0)


@effect
def RedlineWarning():
    """Urgent double brass-gauge warning chirp when manifold heat hits redline."""
    rng = rng_for("redlinewarning")
    seconds = 0.44
    t = clock(seconds)
    out = np.zeros(len(t))
    p = clock(0.14)
    chirp = (np.sin(TWO_PI * 1244.5 * p) * 0.60 + np.sin(TWO_PI * 1864.7 * p) * 0.26) * rise(p, 0.003) * decay(p, 0.07)
    at(out, 0.0, chirp, 1.0)
    at(out, 0.18, chirp * 1.1, 1.0)
    fade = np.clip((t[-1] - t) / 0.05, 0.0, 1.0)
    return wide(out * fade, rng, 6.0)


@effect
def ManifoldBlowout():
    """Sharp valve pop followed by hissing steam vent and turbine sputter."""
    rng = rng_for("manifoldblowout")
    seconds = 0.92
    t = clock(seconds)
    pop = sweep(260.0 - 190.0 * np.clip(t / 0.09, 0.0, 1.0)) * rise(t, 0.002) * decay(t, 0.11) * 1.25
    hiss = band(white(len(t), rng), 1100.0, 5600.0) * rise(t, 0.025) * decay(t, 0.42) * 0.85
    sputter = (0.5 + 0.5 * np.sin(TWO_PI * 14.0 * t)) * band(white(len(t), rng), 260.0, 900.0) * decay(t, 0.46) * 0.45
    fade = np.clip((t[-1] - t) / 0.09, 0.0, 1.0)
    return wide((pop + hiss + sputter) * fade, rng, 11.0)


@effect
def PhotoFinishBell():
    """Resonant brass finish-line bell with triumphant harmonic shimmer."""
    rng = rng_for("photofinishbell")
    seconds = 1.05
    t = clock(seconds)
    bell = (
        np.sin(TWO_PI * 659.25 * t) * 0.55 * decay(t, 0.52)
        + np.sin(TWO_PI * 1318.5 * t) * 0.34 * decay(t, 0.38)
        + np.sin(TWO_PI * 1975.5 * t) * 0.20 * decay(t, 0.26)
        + np.sin(TWO_PI * 2637.0 * t) * 0.12 * decay(t, 0.18)
    ) * rise(t, 0.002)
    strike = band(white(len(t), rng), 1800.0, 5400.0) * decay(t, 0.018) * 0.40
    fade = np.clip((t[-1] - t) / 0.10, 0.0, 1.0)
    return wide((bell + strike) * fade, rng, 9.0)


def check(name, signal):
    """What a person would notice first: clipping, silence and clicks at either end."""
    problems = []
    peak = float(np.max(np.abs(signal)))
    if peak >= 0.9999:
        problems.append("clips")
    rms = float(np.sqrt(np.mean(signal ** 2)))
    if rms < 0.01:
        problems.append("nearly silent")
    if name in LOOPS:
        jump = float(np.max(np.abs(signal[-1] - signal[0])))
        typical = float(np.percentile(np.abs(np.diff(signal, axis=0)), 99.9))
        if jump > max(typical * 1.5, 0.02):
            problems.append(f"loop seam jumps {jump:.3f}")
    else:
        if float(np.max(np.abs(signal[0]))) > 0.01:
            problems.append("starts with a click")
        if float(np.max(np.abs(signal[-1]))) > 0.01:
            problems.append("ends with a click")
    return {"seconds": round(signal.shape[0] / SR, 3), "peak_dbfs": round(20.0 * np.log10(max(peak, 1e-9)), 2),
            "rms_dbfs": round(20.0 * np.log10(max(rms, 1e-9)), 2), "problems": problems}


def render(name):
    """Renders one effect: DC removed, faded at the ends and normalized."""
    signal = np.asarray(EFFECTS[name](), dtype=np.float64)
    if signal.ndim == 1:
        signal = stereo(signal)
    signal = signal - signal.mean(axis=0, keepdims=True)
    peak = float(np.max(np.abs(signal))) or 1.0
    signal = signal / peak * TARGET_PEAK
    if name not in LOOPS:
        n_in, n_out = int(0.002 * SR), min(int(0.03 * SR), signal.shape[0] // 3)
        signal[:n_in] *= np.linspace(0.0, 1.0, n_in)[:, None]
        signal[-n_out:] *= np.linspace(1.0, 0.0, n_out)[:, None]
    return signal.astype(np.float32)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render sound effects.")
    parser.add_argument("--out", default="output/sfx")
    parser.add_argument("--only", nargs="*", help="render just these effects")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args(argv)
    if args.list:
        print("\n".join(EFFECTS))
        return 0
    unknown = set(args.only or []) - set(EFFECTS)
    if unknown:
        print(f"ERROR: unknown effects: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 1
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report = {}
    failed = 0
    for name in args.only or EFFECTS:
        signal = render(name)
        output.write_wav(out / f"{name}.wav", signal, SR)
        report[name] = check(name, signal)
        failed += bool(report[name]["problems"])
        print(f"{name:16s} {report[name]['seconds']:5.2f}s  peak {report[name]['peak_dbfs']:6.2f}  rms {report[name]['rms_dbfs']:7.2f}  {'; '.join(report[name]['problems'])}")
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(report)} effects, {failed} with problems, in {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
